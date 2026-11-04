using System.Text.Json;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Isbilir.Domain.Entities;
using Isbilir.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Approvals;

/// <summary>
/// İnsan onayı akışı. Agent'ın "yazma" araçları işlemi yapmaz, burada bir talep açar. İşlem ancak yetkili
/// bir kişi onaylayınca gerçekleşir (ör. parça siparişi onaylanınca stok rezerve edilir).
/// </summary>
public class ApprovalService(IApplicationDbContext db, ICurrentUser currentUser, TimeProvider clock) : IApprovalService
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);
    private const int MaxQtyPerItem = 20;

    public async Task<IReadOnlyList<ApprovalDto>> ListAsync(string? status, CancellationToken ct)
    {
        var userId = currentUser.UserId ?? throw new ForbiddenException("Kullanıcı bilinmiyor.");
        var decidable = ApprovalPolicy.DecidableTypes(currentUser);
        var q = db.ApprovalRequests.AsNoTracking()
            .Where(a => a.RequestedById == userId || decidable.Contains(a.Type));
        if (Enum.TryParse<ApprovalStatus>(status, true, out var s)) q = q.Where(a => a.Status == s);

        var rows = await q.OrderByDescending(a => a.CreatedAt).Take(200).Select(Projection).ToListAsync(ct);
        return rows.Select(ToDto).ToList();
    }

    public async Task<ApprovalDto> GetAsync(int id, CancellationToken ct)
    {
        var row = await db.ApprovalRequests.AsNoTracking().Where(a => a.Id == id).Select(Projection).FirstOrDefaultAsync(ct)
                  ?? throw new NotFoundException("Onay talebi bulunamadı.");
        var dto = ToDto(row);
        if (row.RequestedById != currentUser.UserId && !ApprovalPolicy.DecidableTypes(currentUser).Contains(row.Type))
            throw new NotFoundException("Onay talebi bulunamadı.");
        return dto;
    }

    public async Task<ApprovalDto> CreateAsync(CreateApprovalRequest request, CancellationToken ct)
    {
        var userId = currentUser.UserId ?? throw new ForbiddenException("Kullanıcı bilinmiyor.");
        if (!Enum.TryParse<ApprovalType>(request.Type, true, out var type) || !Enum.IsDefined(type))
            throw new BusinessRuleException($"Geçersiz onay türü: {request.Type}");
        if (!ApprovalPolicy.CanRequest(type, currentUser))
            throw new ForbiddenException($"{currentUser.PrimaryRole} rolü {type} talebi açamaz.");
        var via = Enum.TryParse<RequestSource>(request.RequestedVia, true, out var v) ? v : RequestSource.Manual;

        // Payload türüne göre doğrulanır: agent'ın (ya da kötü niyetli bir metnin) ürettiği talep,
        // kullanıcının yetkisi dışındaki bir makine veya olmayan bir parça için açılamaz.
        string payload = type switch
        {
            ApprovalType.PartOrder => await ValidatePartOrderAsync(request.Payload, ct),
            ApprovalType.CustomerReply => await ValidateCustomerReplyAsync(request.Payload, ct),
            _ => throw new BusinessRuleException($"{type} talebi bu uç noktadan açılamaz."),
        };

        var summary = string.IsNullOrWhiteSpace(request.Summary) ? type.ToString() : request.Summary.Trim();
        var entity = new ApprovalRequest
        {
            Type = type,
            Summary = summary.Length > 300 ? summary[..300] : summary,
            Payload = payload,
            Status = ApprovalStatus.Pending,
            RequestedById = userId,
            RequestedVia = via,
            CreatedAt = clock.GetUtcNow().UtcDateTime,
        };
        db.ApprovalRequests.Add(entity);
        await db.SaveChangesAsync(ct);
        return await GetAsync(entity.Id, ct);
    }

    public async Task<ApprovalDto> DecideAsync(int id, DecideApprovalRequest request, CancellationToken ct)
    {
        var entity = await db.ApprovalRequests.FirstOrDefaultAsync(a => a.Id == id, ct)
                     ?? throw new NotFoundException("Onay talebi bulunamadı.");
        if (!ApprovalPolicy.CanDecide(entity.Type, entity.RequestedById, currentUser))
        {
            throw entity.RequestedById == currentUser.UserId
                ? new ForbiddenException("Kendi açtığınız talebi onaylayamazsınız (dört göz ilkesi).")
                : new ForbiddenException("Bu talep türünde karar yetkiniz yok.");
        }
        if (entity.Status != ApprovalStatus.Pending)
            throw new BusinessRuleException($"Talep zaten sonuçlanmış: {entity.Status}.");
        if (!request.Approve && string.IsNullOrWhiteSpace(request.Note))
            throw new BusinessRuleException("Ret için gerekçe yazılmalı.");

        if (request.Approve) await ExecuteAsync(entity, ct);

        entity.Status = request.Approve ? ApprovalStatus.Approved : ApprovalStatus.Rejected;
        entity.DecidedById = currentUser.UserId;
        entity.DecidedAt = clock.GetUtcNow().UtcDateTime;
        entity.DecisionNote = request.Note?.Trim();
        await db.SaveChangesAsync(ct);   // işlem + karar tek transaction
        return await GetAsync(id, ct);
    }

    // ------------------------------------------------------------------ onay sonrası işlem
    private async Task ExecuteAsync(ApprovalRequest entity, CancellationToken ct)
    {
        if (entity.Type == ApprovalType.PartOrder)
        {
            var order = JsonSerializer.Deserialize<PartOrderPayload>(entity.Payload, Json)!;
            var partNos = order.Items.Select(i => i.PartNo).ToList();
            var parts = await db.Parts.Where(p => partNos.Contains(p.PartNo)).ToDictionaryAsync(p => p.PartNo, ct);
            foreach (var item in order.Items)
            {
                var part = parts[item.PartNo];
                if (part.StockQty < item.Qty)
                    throw new BusinessRuleException($"{item.PartNo} için stok yetersiz ({part.StockQty} adet var, {item.Qty} isteniyor).");
                part.StockQty -= item.Qty;   // stok rezervasyonu (basitleştirilmiş sipariş)
            }
        }
        // CustomerReply: onaylanan metin gönderilmeye hazırdır. E-posta entegrasyonu kapsam dışı;
        // onay kaydı ve metin denetim için saklanır.
    }

    // ------------------------------------------------------------------ doğrulama
    private async Task<string> ValidatePartOrderAsync(JsonElement payload, CancellationToken ct)
    {
        var order = Deserialize<PartOrderPayload>(payload);
        if (string.IsNullOrWhiteSpace(order.SerialNo) || order.Items is not { Count: > 0 })
            throw new BusinessRuleException("Seri no ve en az bir parça gerekli.");

        var serial = order.SerialNo.Trim().ToUpperInvariant();
        var modelId = await db.Machines.VisibleTo(currentUser).Where(m => m.SerialNo == serial)
            .Select(m => (int?)m.ModelId).FirstOrDefaultAsync(ct)
            ?? throw new NotFoundException($"{serial} seri numaralı makine bulunamadı.");

        var items = order.Items
            .GroupBy(i => i.PartNo.Trim().ToUpperInvariant())
            .Select(g => new PartOrderItem(g.Key, g.Sum(i => i.Qty)))
            .ToList();
        if (items.Any(i => i.Qty is < 1 or > MaxQtyPerItem))
            throw new BusinessRuleException($"Parça adedi 1-{MaxQtyPerItem} arasında olmalı.");

        var partNos = items.Select(i => i.PartNo).ToList();
        var compatible = await db.Parts.Where(p => partNos.Contains(p.PartNo))
            .Select(p => new { p.PartNo, Compatible = p.CompatibleModels.Any(m => m.Id == modelId) })
            .ToListAsync(ct);
        var missing = partNos.Except(compatible.Select(c => c.PartNo)).ToList();
        if (missing.Count > 0) throw new BusinessRuleException($"Parça bulunamadı: {string.Join(", ", missing)}");
        var incompatible = compatible.Where(c => !c.Compatible).Select(c => c.PartNo).ToList();
        if (incompatible.Count > 0)
            throw new BusinessRuleException($"Parça bu makine modeliyle uyumlu değil: {string.Join(", ", incompatible)}");

        return JsonSerializer.Serialize(new PartOrderPayload(serial, items, order.Reason?.Trim()), Json);
    }

    private async Task<string> ValidateCustomerReplyAsync(JsonElement payload, CancellationToken ct)
    {
        var reply = Deserialize<CustomerReplyPayload>(payload);
        if (string.IsNullOrWhiteSpace(reply.Message) || reply.Message.Length > 4000)
            throw new BusinessRuleException("Yanıt metni 1-4000 karakter olmalı.");
        if (reply.TicketId is int ticketId && !await db.Tickets.VisibleTo(currentUser).AnyAsync(t => t.Id == ticketId, ct))
            throw new NotFoundException("Talep bulunamadı.");
        return JsonSerializer.Serialize(reply with { Message = reply.Message.Trim() }, Json);
    }

    private static T Deserialize<T>(JsonElement payload)
    {
        try
        {
            return payload.Deserialize<T>(Json) ?? throw new BusinessRuleException("Talep içeriği boş.");
        }
        catch (JsonException ex)
        {
            throw new BusinessRuleException($"Talep içeriği geçersiz: {ex.Message}");
        }
    }

    // ------------------------------------------------------------------ projeksiyon
    private sealed record Row(int Id, ApprovalType Type, string Summary, string Payload, ApprovalStatus Status,
        Guid RequestedById, string RequestedByName, RequestSource RequestedVia, Guid? DecidedById, string? DecidedByName,
        string? DecisionNote, DateTime CreatedAt, DateTime? DecidedAt);

    private static readonly System.Linq.Expressions.Expression<Func<ApprovalRequest, Row>> Projection = a => new Row(
        a.Id, a.Type, a.Summary, a.Payload, a.Status, a.RequestedById, a.RequestedBy.FullName, a.RequestedVia,
        a.DecidedById, a.DecidedBy == null ? null : a.DecidedBy.FullName, a.DecisionNote, a.CreatedAt, a.DecidedAt);

    private ApprovalDto ToDto(Row r) => new(
        r.Id, r.Type.ToString(), r.Summary, JsonDocument.Parse(r.Payload).RootElement.Clone(), r.Status.ToString(),
        r.RequestedById, r.RequestedByName, r.RequestedVia.ToString(), r.DecidedById, r.DecidedByName, r.DecisionNote,
        r.CreatedAt, r.DecidedAt,
        r.Status == ApprovalStatus.Pending && ApprovalPolicy.CanDecide(r.Type, r.RequestedById, currentUser));
}
