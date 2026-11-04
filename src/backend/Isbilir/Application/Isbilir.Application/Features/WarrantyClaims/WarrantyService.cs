using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Isbilir.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.WarrantyClaims;

public class WarrantyService(
    IApplicationDbContext db,
    ICurrentUser currentUser,
    IAiServiceClient ai,
    AuditWriter audit,
    TimeProvider clock) : IWarrantyService
{
    private static readonly string[] AssessRoles = [AppRoles.WarrantySpecialist, AppRoles.SshManager, AppRoles.SystemAdmin];
    private static readonly string[] DecideRoles = [AppRoles.WarrantySpecialist];

    public async Task<IReadOnlyList<WarrantyClaimListItemDto>> ListAsync(bool pendingOnly, int take, CancellationToken ct)
    {
        var q = db.WarrantyClaims.AsNoTracking().VisibleTo(currentUser);
        if (pendingOnly) q = q.Where(w => w.Decision == null);
        return await q.OrderByDescending(w => w.CreatedAt).Take(Math.Clamp(take, 1, 200))
            .Select(w => new WarrantyClaimListItemDto(
                w.Id, w.SerialNo, w.Machine.Model.Code, w.Machine.Customer.Title, w.CreatedAt,
                w.ServiceRecord.ErrorCode, w.ServiceRecord.Diagnosis,
                w.AiSuggestion == null ? null : w.AiSuggestion.ToString(),
                w.Decision == null ? null : w.Decision.ToString()))
            .ToListAsync(ct);
    }

    public async Task<WarrantyClaimDetailDto> GetAsync(int id, CancellationToken ct)
    {
        var c = await LoadAsync(id, ct);
        var rules = WarrantyRules.Evaluate(c.SoldAt, c.WarrantyMonths, DateOnly.FromDateTime(c.ServiceDate),
            c.ClosedAt is not null, !string.IsNullOrWhiteSpace(c.Diagnosis));
        return new WarrantyClaimDetailDto(
            c.Id, c.SerialNo, c.ModelCode, c.ModelName, c.CustomerTitle, c.SoldAt,
            Common.Warranty.EndDate(c.SoldAt, c.WarrantyMonths), c.ServiceRecordId, c.ServiceDate,
            c.ErrorCode, c.Symptom, c.Diagnosis, c.ActionTaken, c.Parts, rules,
            c.AiSuggestion?.ToString(), c.AiReasoning, c.Decision?.ToString(), c.DecidedByName, c.DecidedAt, c.CreatedAt);
    }

    public async Task<WarrantyAssessmentDto> AssessAsync(int id, bool save, CancellationToken ct)
    {
        if (!AssessRoles.Any(currentUser.IsInRole)) throw new ForbiddenException("Garanti ön değerlendirmesi yetkiniz yok.");
        var c = await LoadAsync(id, ct);
        var serviceDate = DateOnly.FromDateTime(c.ServiceDate);
        var rules = WarrantyRules.Evaluate(c.SoldAt, c.WarrantyMonths, serviceDate, c.ClosedAt is not null,
            !string.IsNullOrWhiteSpace(c.Diagnosis));

        WarrantyAssessmentDto result;
        var failed = rules.Where(r => !r.Passed).ToList();
        if (failed.Count > 0)
        {
            // 1. katman reddetti: LLM'e sorulmaz. Servis kaydı eksikse karar verilemez (NeedsReview).
            var suggestion = failed.Any(r => r.Rule == "service_record") && failed.Count == 1
                ? WarrantyDecision.NeedsReview : WarrantyDecision.Rejected;
            result = new WarrantyAssessmentDto(id, suggestion.ToString(),
                "Kesin kural: " + string.Join(" ", failed.Select(r => r.Detail)), "rules", rules, [], [], 0m, 0);
        }
        else
        {
            var end = Common.Warranty.EndDate(c.SoldAt, c.WarrantyMonths);
            var aiResult = await ai.AssessWarrantyAsync(new WarrantyAiInput(
                id, c.SerialNo, c.ModelCode, c.ErrorCode, c.Symptom, c.Diagnosis, c.ActionTaken,
                c.Parts, serviceDate.ToString("yyyy-MM-dd"), end.ToString("yyyy-MM-dd")), ct);
            var usage = new LlmUsage(aiResult.Usage.Model, aiResult.Usage.Provider, aiResult.Usage.InputTokens,
                aiResult.Usage.OutputTokens, aiResult.Usage.LatencyMs, aiResult.Usage.CostUsd);
            if (currentUser.UserId is Guid uid)
                audit.Add(uid, "warranty.assess", $"claim:{id}", usage, sources: aiResult.Citations);
            result = new WarrantyAssessmentDto(id, aiResult.Suggestion, aiResult.Reasoning, "llm", rules,
                aiResult.MisuseIndicators, aiResult.Citations.Select(x => $"{x.SourcePath} > {x.SectionPath}").ToList(),
                usage.CostUsd, usage.LatencyMs);
        }

        if (save)
        {
            var claim = await db.WarrantyClaims.FirstAsync(w => w.Id == id, ct);
            claim.AiSuggestion = Enum.Parse<WarrantyDecision>(result.Suggestion);
            claim.AiReasoning = result.Reasoning.Length > 2000 ? result.Reasoning[..2000] : result.Reasoning;
        }
        await db.SaveChangesAsync(ct);   // öneri + audit kaydı
        return result;
    }

    public async Task<WarrantyClaimDetailDto> DecideAsync(int id, WarrantyDecisionRequest request, CancellationToken ct)
    {
        if (!DecideRoles.Any(currentUser.IsInRole))
            throw new ForbiddenException("Garanti kararını yalnızca garanti uzmanı verir.");
        if (!Enum.TryParse<WarrantyDecision>(request.Decision, true, out var decision) || decision == WarrantyDecision.NeedsReview)
            throw new BusinessRuleException("Karar Approved ya da Rejected olmalı.");

        var claim = await db.WarrantyClaims.VisibleTo(currentUser).FirstOrDefaultAsync(w => w.Id == id, ct)
                    ?? throw new NotFoundException("Garanti talebi bulunamadı.");
        if (claim.Decision is not null) throw new BusinessRuleException("Bu talep için karar zaten verilmiş.");

        claim.Decision = decision;
        claim.DecidedById = currentUser.UserId;
        claim.DecidedAt = clock.GetUtcNow().UtcDateTime;
        await db.SaveChangesAsync(ct);
        return await GetAsync(id, ct);
    }

    private sealed record ClaimRow(
        int Id, string SerialNo, string ModelCode, string ModelName, int WarrantyMonths, string CustomerTitle,
        DateOnly SoldAt, int ServiceRecordId, DateTime ServiceDate, DateTime? ClosedAt, string? ErrorCode,
        string Symptom, string? Diagnosis, string? ActionTaken, List<string> Parts,
        WarrantyDecision? AiSuggestion, string? AiReasoning, WarrantyDecision? Decision, string? DecidedByName,
        DateTime? DecidedAt, DateTime CreatedAt);

    private async Task<ClaimRow> LoadAsync(int id, CancellationToken ct) =>
        await db.WarrantyClaims.AsNoTracking().VisibleTo(currentUser)
            .Where(w => w.Id == id)
            .Select(w => new ClaimRow(
                w.Id, w.SerialNo, w.Machine.Model.Code, w.Machine.Model.Name, w.Machine.Model.WarrantyMonths,
                w.Machine.Customer.Title, w.Machine.SoldAt, w.ServiceRecordId, w.ServiceRecord.CreatedAt,
                w.ServiceRecord.ClosedAt, w.ServiceRecord.ErrorCode, w.ServiceRecord.Symptom, w.ServiceRecord.Diagnosis,
                w.ServiceRecord.ActionTaken,
                w.ServiceRecord.Parts.Select(p => p.Part.Name + " (" + p.PartNo + ")").ToList(),
                w.AiSuggestion, w.AiReasoning, w.Decision, w.DecidedBy == null ? null : w.DecidedBy.FullName,
                w.DecidedAt, w.CreatedAt))
            .FirstOrDefaultAsync(ct)
        ?? throw new NotFoundException("Garanti talebi bulunamadı.");
}
