using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Domain.Entities;

namespace Isbilir.Application.Common.Auditing;

/// <summary>
/// Her AI işlemini (soru, kaynaklar, araç çağrıları, token, maliyet) audit log'a yazar.
/// Kayıtlar yalnızca eklenir; DbContext güncelleme/silmeyi engeller.
/// Prompt'un kendisi yerine SHA-256 özeti saklanır: aynı sorunun tekrarı izlenebilir ama içerik
/// (kişisel veri olabilir) log'a düşmez. Kısaltılmış metin Faz 4'te KVKK maskelemesinden sonra yazılacak.
/// </summary>
public class AuditWriter(IApplicationDbContext db, TimeProvider clock)
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    public void Add(Guid userId, string action, string prompt, LlmUsage usage,
        object? sources = null, object? toolCalls = null, string? traceId = null)
    {
        db.AuditLogs.Add(new AuditLog
        {
            UserId = userId,
            Action = action,
            PromptHash = Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(prompt))),
            MaskedPrompt = null,
            SourcesUsed = sources is null ? null : JsonSerializer.Serialize(sources, Json),
            ToolCalls = toolCalls is null ? null : JsonSerializer.Serialize(toolCalls, Json),
            Model = usage.Model.Length > 50 ? usage.Model[..50] : usage.Model,
            InputTokens = usage.InputTokens,
            OutputTokens = usage.OutputTokens,
            CostUsd = usage.CostUsd,
            LatencyMs = usage.LatencyMs,
            TraceId = traceId,
            CreatedAt = clock.GetUtcNow().UtcDateTime,
        });
    }
}
