using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Isbilir.Domain.Entities;
using Isbilir.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.ServiceReports;

public interface IServiceReportService
{
    /// <summary>Ses ya da metinden servis formu TASLAĞI. Hiçbir şey kaydedilmez.</summary>
    Task<ServiceReportDraftDto> DraftAsync(int ticketId, string? transcript, byte[]? audio, string? mimeType, CancellationToken ct);

    /// <summary>Teknisyenin kontrol edip onayladığı formu servis kaydı olarak kaydeder.</summary>
    Task<int> SubmitAsync(SubmitServiceReportRequest request, CancellationToken ct);
}

/// <summary>
/// Sesli servis raporu. Akış: ses -> yazı -> form taslağı (AI) -> teknisyen düzeltir/onaylar -> kayıt (.NET).
/// Form teknisyen onayı olmadan veritabanına yazılmaz; parça ve hata kodları kayıttan önce doğrulanır.
/// </summary>
public class ServiceReportService(
    IApplicationDbContext db, ICurrentUser currentUser, IAiServiceClient ai, AuditWriter audit, TimeProvider clock)
    : IServiceReportService
{
    private static readonly string[] Roles = [AppRoles.FieldTechnician, AppRoles.DealerTechnician, AppRoles.SshManager, AppRoles.SystemAdmin];
    private const int MaxAudioBytes = 10 * 1024 * 1024;

    public async Task<ServiceReportDraftDto> DraftAsync(int ticketId, string? transcript, byte[]? audio, string? mimeType,
        CancellationToken ct)
    {
        EnsureRole();
        if (audio is { Length: > MaxAudioBytes }) throw new BusinessRuleException("Ses kaydı en fazla 10 MB olabilir.");
        if ((audio is null || audio.Length == 0) && string.IsNullOrWhiteSpace(transcript))
            throw new BusinessRuleException("Ses kaydı ya da metin gerekli.");

        var ticket = await db.Tickets.AsNoTracking().VisibleTo(currentUser).Where(t => t.Id == ticketId)
            .Select(t => new { t.Id, t.SerialNo }).FirstOrDefaultAsync(ct) ?? throw new NotFoundException("Talep bulunamadı.");

        var result = await ai.VoiceReportAsync(new VoiceAiRequest(transcript,
            audio is { Length: > 0 } ? Convert.ToBase64String(audio) : null, mimeType ?? "audio/webm", ticket.SerialNo), ct);

        var notes = new List<string>(result.Warnings);
        var serial = (result.Form.SerialNo ?? ticket.SerialNo)?.Trim().ToUpperInvariant();
        if (ticket.SerialNo is not null && serial != ticket.SerialNo)
        {
            notes.Add($"Notta geçen seri no ({serial}) talepteki makineyle ({ticket.SerialNo}) aynı değil; talepteki kullanıldı.");
            serial = ticket.SerialNo;
        }
        var machine = serial is null ? null : await db.Machines.VisibleTo(currentUser).Where(m => m.SerialNo == serial)
            .Select(m => new { m.ModelId, ModelCode = m.Model.Code }).FirstOrDefaultAsync(ct);
        if (serial is not null && machine is null) notes.Add($"{serial} seri numaralı makine bulunamadı.");

        var errorCode = result.Form.ErrorCode?.Trim().ToUpperInvariant();
        if (errorCode is not null && machine is not null
            && !await db.ErrorCodes.AnyAsync(e => e.Code == errorCode && e.ModelId == machine.ModelId, ct))
            notes.Add($"{errorCode} bu modelin hata kodu değil; kontrol edin.");

        var parts = new List<ResolvedPartDto>();
        foreach (var p in result.Form.Parts ?? [])
            parts.Add(await ResolvePartAsync(p, machine?.ModelId, ct));
        if (result.Masked is { Count: > 0 })
            notes.Add("KVKK: " + string.Join(", ", result.Masked.Select(m => $"{m.Value} {m.Key}")) + " LLM'e maskeli gönderildi.");

        var usage = new LlmUsage(result.Usage.Model, result.Usage.Provider, result.Usage.InputTokens, result.Usage.OutputTokens,
            result.Usage.LatencyMs, result.Usage.CostUsd);
        audit.Add(currentUser.UserId!.Value, "voice.report", result.Transcript, usage);
        await db.SaveChangesAsync(ct);

        return new ServiceReportDraftDto(ticketId, serial, result.Transcript, result.Form with { ErrorCode = errorCode }, parts, notes,
            result.SttProvider, usage.CostUsd, usage.LatencyMs);
    }

    public async Task<int> SubmitAsync(SubmitServiceReportRequest r, CancellationToken ct)
    {
        EnsureRole();
        if (string.IsNullOrWhiteSpace(r.Symptom) || string.IsNullOrWhiteSpace(r.Diagnosis) || string.IsNullOrWhiteSpace(r.ActionTaken))
            throw new BusinessRuleException("Belirti, teşhis ve yapılan işlem zorunlu.");
        var ticket = await db.Tickets.VisibleTo(currentUser).FirstOrDefaultAsync(t => t.Id == r.TicketId, ct)
                     ?? throw new NotFoundException("Talep bulunamadı.");
        var serial = r.SerialNo.Trim().ToUpperInvariant();
        var machine = await db.Machines.VisibleTo(currentUser).Where(m => m.SerialNo == serial)
            .Select(m => new { m.SerialNo, m.ModelId, m.CustomerId }).FirstOrDefaultAsync(ct)
            ?? throw new NotFoundException("Makine bulunamadı.");
        if (machine.CustomerId != ticket.CustomerId) throw new BusinessRuleException("Makine bu talebin müşterisine ait değil.");

        var parts = (r.Parts ?? []).GroupBy(p => p.PartNo.Trim().ToUpperInvariant())
            .Select(g => new SubmitPart(g.Key, g.Sum(x => x.Qty))).ToList();
        foreach (var p in parts)
        {
            if (p.Qty is < 1 or > 20) throw new BusinessRuleException($"{p.PartNo}: adet 1-20 olmalı.");
            var ok = await db.Parts.AnyAsync(x => x.PartNo == p.PartNo && x.CompatibleModels.Any(m => m.Id == machine.ModelId), ct);
            if (!ok) throw new BusinessRuleException($"{p.PartNo} bulunamadı ya da bu modelle uyumlu değil.");
        }

        var now = clock.GetUtcNow().UtcDateTime;
        var record = new ServiceRecord
        {
            TicketId = ticket.Id,
            SerialNo = machine.SerialNo,
            TechnicianId = currentUser.UserId!.Value,
            Symptom = r.Symptom.Trim(),
            ErrorCode = r.ErrorCode?.Trim().ToUpperInvariant(),
            Diagnosis = r.Diagnosis.Trim(),
            ActionTaken = r.ActionTaken.Trim(),
            DurationMin = r.DurationMin,
            FirstTimeFix = r.FirstTimeFix,
            CreatedAt = now,
            ClosedAt = now,
        };
        foreach (var p in parts) record.Parts.Add(new ServiceRecordPart { PartNo = p.PartNo, Qty = p.Qty });
        db.ServiceRecords.Add(record);
        if (ticket.Status is not (TicketStatus.Resolved or TicketStatus.Closed)) ticket.Status = TicketStatus.Resolved;
        await db.SaveChangesAsync(ct);
        return record.Id;
    }

    private async Task<ResolvedPartDto> ResolvePartAsync(VoicePart p, int? modelId, CancellationToken ct)
    {
        // Parça numarası söylendiyse doğrulanır; yalnızca adı söylendiyse modelle uyumlu parçalarda ada göre aranır.
        var q = db.Parts.AsNoTracking().AsQueryable();
        if (modelId is int mid) q = q.Where(x => x.CompatibleModels.Any(m => m.Id == mid));
        if (!string.IsNullOrWhiteSpace(p.PartNo))
        {
            var exists = await db.Parts.AnyAsync(x => x.PartNo == p.PartNo, ct);
            var compatible = exists && await q.AnyAsync(x => x.PartNo == p.PartNo, ct);
            return new ResolvedPartDto(p.PartNo, p.Name, p.Qty, compatible,
                !exists ? "Parça bulunamadı" : compatible ? null : "Bu modelle uyumlu değil");
        }
        var name = (p.Name ?? "").Trim();
        if (name.Length < 3) return new ResolvedPartDto(null, p.Name, p.Qty, false, "Parça belirlenemedi");
        var matches = await q.Where(x => x.Name.Contains(name)).Select(x => new { x.PartNo, x.Name }).Take(3).ToListAsync(ct);
        return matches.Count == 1
            ? new ResolvedPartDto(matches[0].PartNo, matches[0].Name, p.Qty, true, "Ada göre eşleştirildi")
            : new ResolvedPartDto(null, p.Name, p.Qty, false, matches.Count == 0 ? "Eşleşen parça yok" : "Birden çok parça eşleşti; seçin");
    }

    private void EnsureRole()
    {
        if (!Roles.Any(currentUser.IsInRole)) throw new ForbiddenException("Servis raporu yalnızca teknisyenler içindir.");
    }
}
