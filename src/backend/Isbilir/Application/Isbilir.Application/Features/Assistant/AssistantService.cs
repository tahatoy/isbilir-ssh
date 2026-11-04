using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Assistant;

/// <summary>
/// Teşhis asistanı. Kullanıcı kimliği ve yetkisi burada (.NET) belirlenir, Python agent'a iletilir.
/// Agent'ın araçları .NET API'sine kullanıcının kendi token'ıyla döner; yani agent kullanıcının göremediği
/// hiçbir veriyi göremez. Her konuşma adımı audit log'a yazılır (kaynaklar, araç çağrıları, token, maliyet).
/// </summary>
public class AssistantService(
    IApplicationDbContext db,
    ICurrentUser currentUser,
    IAiServiceClient ai,
    AuditWriter audit) : IAssistantService
{
    public async Task<AssistantReplyDto> ChatAsync(AssistantChatRequest request, CancellationToken ct)
    {
        var userId = currentUser.UserId ?? throw new ForbiddenException("Kullanıcı bilinmiyor.");
        var token = currentUser.AccessToken ?? throw new ForbiddenException("Erişim token'ı bulunamadı.");
        if (string.IsNullOrWhiteSpace(request.Message) || request.Message.Length > 4000)
            throw new BusinessRuleException("Mesaj 1-4000 karakter olmalı.");

        string? serial = request.SerialNo?.Trim().ToUpperInvariant();
        if (!string.IsNullOrEmpty(serial) && !await db.Machines.VisibleTo(currentUser).AnyAsync(m => m.SerialNo == serial, ct))
            throw new NotFoundException($"{serial} seri numaralı makine bulunamadı.");
        if (request.TicketId is int ticketId && !await db.Tickets.VisibleTo(currentUser).AnyAsync(t => t.Id == ticketId, ct))
            throw new NotFoundException("Talep bulunamadı.");

        var department = await db.Users.Where(u => u.Id == userId)
            .Select(u => u.Department ?? (u.DealerId != null ? "Bayi" : null)).FirstOrDefaultAsync(ct);

        var reply = await ai.ChatAsync(new AgentChatRequest(
            request.Message.Trim(),
            (request.History ?? []).TakeLast(12).ToList(),
            new AiUserContext(userId.ToString(), currentUser.PrimaryRole, currentUser.DealerId, department),
            string.IsNullOrEmpty(serial) ? null : serial,
            request.TicketId), token, ct);

        var usage = new LlmUsage(reply.Usage.Model, reply.Usage.Provider, reply.Usage.InputTokens,
            reply.Usage.OutputTokens, reply.Usage.LatencyMs, reply.Usage.CostUsd);
        audit.Add(userId, "assistant.chat", request.Message, usage,
            sources: reply.Sources.Select(s => new { s.Ref, s.SourcePath, s.SectionPath }),
            toolCalls: reply.ToolCalls, traceId: reply.TraceId);
        await db.SaveChangesAsync(ct);

        return new AssistantReplyDto(reply.Answer, reply.Citations, reply.ToolCalls, reply.Approvals, reply.Warnings,
            usage.Model, usage.Provider, usage.InputTokens, usage.OutputTokens, usage.CostUsd, usage.LatencyMs, reply.Steps,
            reply.Masked ?? new Dictionary<string, int>(), reply.TraceId);
    }
}
