using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Privacy;
using Isbilir.Application.Common.Security;
using Isbilir.Domain.Entities;
using Isbilir.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Tickets;

public class TicketService(
    IApplicationDbContext db,
    ICurrentUser currentUser,
    ITicketExtractor extractor,
    AuditWriter audit,
    TimeProvider clock) : ITicketService
{
    private const string DefaultRegion = "Merkez";

    public async Task<PagedResult<TicketListItemDto>> ListAsync(TicketQuery query, CancellationToken ct)
    {
        var q = db.Tickets.AsNoTracking().VisibleTo(currentUser);
        if (query.UnclassifiedOnly) q = q.Where(t => t.Category == null);
        if (Enum.TryParse<TicketStatus>(query.Status, true, out var status)) q = q.Where(t => t.Status == status);
        if (Enum.TryParse<TicketCategory>(query.Category, true, out var category)) q = q.Where(t => t.Category == category);

        var pageSize = Math.Clamp(query.PageSize, 1, 100);
        var page = Math.Max(1, query.Page);
        var total = await q.CountAsync(ct);
        var items = await q.OrderByDescending(t => t.CreatedAt)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .Select(t => new TicketListItemDto(
                t.Id, t.CreatedAt, t.Channel.ToString(), t.CustomerId, t.Customer.Title, t.SerialNo,
                t.Category == null ? null : t.Category.ToString(),
                t.Priority == null ? null : t.Priority.ToString(),
                t.Status.ToString(), t.AssignedTeam,
                t.RawText.Length > 140 ? t.RawText.Substring(0, 140) + "…" : t.RawText))
            .ToListAsync(ct);
        return new PagedResult<TicketListItemDto>(items, total, page, pageSize);
    }

    public async Task<TicketDetailDto?> GetAsync(int id, CancellationToken ct)
    {
        return await db.Tickets.AsNoTracking().VisibleTo(currentUser)
            .Where(t => t.Id == id)
            .Select(t => new TicketDetailDto(
                t.Id, t.CreatedAt, t.Channel.ToString(), t.CustomerId, t.Customer.Title, t.Customer.City,
                t.Customer.Dealer.Name, t.SerialNo, t.Machine == null ? null : t.Machine.Model.Code, t.RawText,
                t.Category == null ? null : t.Category.ToString(),
                t.Priority == null ? null : t.Priority.ToString(),
                t.Status.ToString(), t.AssignedTeam,
                t.ServiceRecords.OrderByDescending(r => r.CreatedAt)
                    .Select(r => new TicketServiceRecordDto(r.Id, r.CreatedAt, r.ClosedAt, r.ErrorCode, r.Diagnosis))
                    .ToList()))
            .FirstOrDefaultAsync(ct);
    }

    public async Task<TicketDetailDto> CreateAsync(CreateTicketRequest request, CancellationToken ct)
    {
        if (string.IsNullOrWhiteSpace(request.RawText) || request.RawText.Length > 4000)
            throw new BusinessRuleException("Talep metni 1-4000 karakter olmalı.");
        if (!Enum.TryParse<TicketChannel>(request.Channel, true, out var channel))
            throw new BusinessRuleException($"Geçersiz kanal: {request.Channel}");

        var customer = await db.Customers.AsNoTracking()
            .Where(c => c.Id == request.CustomerId)
            .Select(c => new { c.Id, c.DealerId })
            .FirstOrDefaultAsync(ct) ?? throw new NotFoundException("Müşteri bulunamadı.");
        if (currentUser.IsDealerUser && customer.DealerId != currentUser.DealerId)
            throw new NotFoundException("Müşteri bulunamadı.");

        string? serial = null;
        if (!string.IsNullOrWhiteSpace(request.SerialNo))
        {
            serial = request.SerialNo.Trim().ToUpperInvariant();
            var owns = await db.Machines.AnyAsync(m => m.SerialNo == serial && m.CustomerId == customer.Id, ct);
            if (!owns) throw new BusinessRuleException("Seri numarası bu müşteriye ait değil.");
        }

        var ticket = new Ticket
        {
            Channel = channel,
            CustomerId = customer.Id,
            SerialNo = serial,
            RawText = request.RawText.Trim(),
            Status = TicketStatus.New,
            CreatedAt = clock.GetUtcNow().UtcDateTime,
        };
        db.Tickets.Add(ticket);
        await db.SaveChangesAsync(ct);

        if (request.Classify) await ClassifyAsync(ticket.Id, ct);
        return (await GetAsync(ticket.Id, ct))!;
    }

    public async Task<ClassificationResultDto> ClassifyAsync(int id, CancellationToken ct)
    {
        var ticket = await db.Tickets.VisibleTo(currentUser).FirstOrDefaultAsync(t => t.Id == id, ct)
            ?? throw new NotFoundException("Talep bulunamadı.");

        var result = await RunClassificationAsync(ticket.RawText, ticket.CustomerId, ticket.SerialNo, "ticket.classify", ct);

        ticket.Category = Enum.Parse<TicketCategory>(result.Category);
        ticket.Priority = Enum.Parse<TicketPriority>(result.Priority);
        ticket.AssignedTeam = result.AssignedTeam;
        ticket.SerialNo ??= result.SerialNo;
        if (ticket.Status == TicketStatus.New) ticket.Status = TicketStatus.Classified;
        await db.SaveChangesAsync(ct);   // talep güncellemesi ve audit kaydı tek transaction'da
        return result;
    }

    public async Task<ClassificationResultDto> PreviewAsync(ClassifyPreviewRequest request, CancellationToken ct)
    {
        if (string.IsNullOrWhiteSpace(request.RawText) || request.RawText.Length > 4000)
            throw new BusinessRuleException("Talep metni 1-4000 karakter olmalı.");
        var result = await RunClassificationAsync(request.RawText, request.CustomerId, null, "ticket.classify_preview", ct);
        await db.SaveChangesAsync(ct);   // yalnızca audit kaydı
        return result;
    }

    // ------------------------------------------------------------------ çekirdek
    private async Task<ClassificationResultDto> RunClassificationAsync(
        string text, int? customerId, string? existingSerial, string auditAction, CancellationToken ct)
    {
        var codes = await db.ErrorCodes.AsNoTracking()
            .Select(e => new { e.Code, ModelCode = e.Model.Code, e.Description, e.Severity })
            .ToListAsync(ct);
        var hints = codes.Select(c => new ErrorCodeHint(c.Code, c.ModelCode, c.Description)).ToList();

        // KVKK: talep metnindeki kişisel veri (telefon, e-posta, TCKN, IBAN, adres) LLM'e maskeli gider.
        // Seri no, hata kodu ve parça no maskelenmez; kural katmanı onları orijinal metinden okur.
        var masker = new PiiMasker();
        var (x, usage) = await extractor.ExtractAsync(masker.Mask(text), hints, ct);
        x = x with { Summary = masker.Unmask(x.Summary) };
        var notes = new List<string>();
        if (masker.Found.Count > 0)
            notes.Add("KVKK: " + string.Join(", ", masker.Found.Select(f => $"{f.Value} {f.Key}")) + " LLM'e gönderilmeden maskelendi.");

        string? region = null;
        if (customerId is int cid)
        {
            region = await db.Customers.Where(c => c.Id == cid).Select(c => c.Dealer.Region).FirstOrDefaultAsync(ct);
            if (region is null) notes.Add($"Müşteri #{cid} bulunamadı.");
        }

        // 1) Seri no: metindeki seri no > LLM > (müşterinin o modelden tek makinesi) > talepte zaten olan.
        string? serial = null, serialSource = null;
        foreach (var candidate in TicketRules.FindSerials(text).Concat(
                     x.SerialNo is null ? [] : TicketRules.FindSerials(x.SerialNo)))
        {
            var owner = await db.Machines.Where(m => m.SerialNo == candidate).Select(m => (int?)m.CustomerId).FirstOrDefaultAsync(ct);
            if (owner is null) { notes.Add($"{candidate} seri numaralı makine bulunamadı."); continue; }
            if (customerId is not null && owner != customerId)
            {
                notes.Add($"{candidate} bu müşteriye ait değil; kullanılmadı.");
                continue;
            }
            serial = candidate; serialSource = "text";
            break;
        }

        // 2) Hata kodu adayları: metinde yazan ve katalogda olan kodlar. Makinenin modeli biliniyorsa yalnızca o
        // modelin kodları geçerlidir. Birden çok aday varsa LLM'in seçtiği kazanır ("K-101 değil E-209" gibi
        // olumsuzlamaları LLM anlar, regex anlamaz); LLM aday dışı bir kod uydurursa kullanılmaz.
        var codeByKey = codes.ToDictionary(c => c.Code);
        string? serialModel = serial is null ? null
            : await db.Machines.Where(m => m.SerialNo == serial).Select(m => m.Model.Code).FirstAsync(ct);
        var candidates = TicketRules.FindCodes(text).Where(codeByKey.ContainsKey).ToList();
        if (serialModel is not null && candidates.Any(c => codeByKey[c].ModelCode == serialModel))
            candidates = candidates.Where(c => codeByKey[c].ModelCode == serialModel).ToList();
        var llmCode = x.ErrorCode is null ? null : TicketRules.FindCodes(x.ErrorCode).FirstOrDefault();
        string? errorCode;
        if (llmCode is not null && candidates.Contains(llmCode)) errorCode = llmCode;
        else if (candidates.Count > 0) errorCode = candidates[0];
        else if (llmCode is not null && codeByKey.TryGetValue(llmCode, out var lc)
                 && (serialModel is null || lc.ModelCode == serialModel)) errorCode = llmCode;
        else
        {
            errorCode = null;
            if (x.ErrorCode is not null) notes.Add($"LLM'in önerdiği hata kodu ({x.ErrorCode}) katalogda ya da bu modelde yok, kullanılmadı.");
        }

        // 3) Model: seri no > hata kodu > metindeki model kodu
        string? modelCode = serialModel;
        modelCode ??= errorCode is null ? null : codeByKey[errorCode].ModelCode;
        if (modelCode is null)
        {
            var models = codes.Select(c => c.ModelCode).ToHashSet();
            modelCode = TicketRules.FindCodes(text).FirstOrDefault(models.Contains)
                        ?? (x.ModelCode is not null && models.Contains(x.ModelCode.ToUpperInvariant()) ? x.ModelCode.ToUpperInvariant() : null);
        }

        if (serial is null && customerId is not null && modelCode is not null)
        {
            var fleet = await db.Machines.Where(m => m.CustomerId == customerId && m.Model.Code == modelCode)
                .Select(m => m.SerialNo).Take(2).ToListAsync(ct);
            if (fleet.Count == 1)
            {
                serial = fleet[0]; serialSource = "customer_fleet";
                notes.Add($"Seri no metinde yok; müşterinin tek {modelCode} makinesi ({serial}) varsayıldı.");
            }
            else if (fleet.Count > 1) notes.Add($"Müşterinin birden çok {modelCode} makinesi var; seri no sorulmalı.");
        }
        if (serial is null && existingSerial is not null) { serial = existingSerial; serialSource = "ticket"; }

        // 4) Kurallar: öncelik ve ekip
        var category = TicketRules.ParseCategory(x.Category);
        ErrorSeverity? severity = errorCode is null ? null : codeByKey[errorCode].Severity;
        var (priority, prioritySource) = TicketRules.DecidePriority(category, severity, TicketRules.ParseUrgency(x.Urgency));
        if (region is null && category is TicketCategory.Malfunction or TicketCategory.Warranty)
            notes.Add("Müşteri bölgesi bilinmiyor; merkez saha ekibine yönlendirildi.");
        var team = TicketRules.DecideTeam(category, region ?? DefaultRegion);

        var partNo = TicketRules.FindPartNumbers(text).FirstOrDefault() ?? x.PartNo;

        if (currentUser.UserId is Guid userId)
            audit.Add(userId, auditAction, text, usage);

        return new ClassificationResultDto(
            category.ToString(), priority.ToString(), team, serial, modelCode, errorCode, partNo,
            x.Summary, prioritySource, serialSource, notes,
            usage.Model, usage.InputTokens, usage.OutputTokens, usage.CostUsd, usage.LatencyMs);
    }
}
