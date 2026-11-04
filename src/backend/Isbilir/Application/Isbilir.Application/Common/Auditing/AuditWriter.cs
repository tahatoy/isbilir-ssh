using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Privacy;
using Isbilir.Domain.Entities;

namespace Isbilir.Application.Common.Auditing;

/// <summary>
/// Her AI işlemini (soru, kaynaklar, araç çağrıları, token, maliyet) audit log'a yazar.
/// Kayıtlar yalnızca eklenir; DbContext güncelleme/silmeyi engeller.
/// Prompt'un SHA-256 özeti ve KVKK maskesinden geçmiş hali (en fazla 4000 karakter) saklanır; ham kişisel veri
/// log'a düşmez.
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
            MaskedPrompt = Truncate(new PiiMasker().Mask(prompt), 4000),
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

    private static string Truncate(string s, int max) => s.Length > max ? s[..max] : s;
}
