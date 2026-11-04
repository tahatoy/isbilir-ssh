using System.Text.Json;
using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;

namespace Isbilir.Application.Features.Analytics;

public interface IAnalyticsService
{
    Task<AnalyticsAiResult> AskAsync(string question, CancellationToken ct);
    Task<JsonElement> TrendsAsync(int months, CancellationToken ct);
    Task<JsonElement> ClustersAsync(int months, CancellationToken ct);
}

/// <summary>
/// Yönetici analizi. Yetki burada: yalnızca SSH yöneticisi ve sistem yöneticisi. Üretilen SQL audit log'a yazılır.
/// SQL'in güvenliği AI servisinde iki katmanlı: doğrulayıcı + yalnızca view okuyabilen veritabanı kullanıcısı.
/// </summary>
public class AnalyticsService(IApplicationDbContext db, ICurrentUser currentUser, IAiServiceClient ai, AuditWriter audit)
    : IAnalyticsService
{
    public async Task<AnalyticsAiResult> AskAsync(string question, CancellationToken ct)
    {
        EnsureManager();
        if (string.IsNullOrWhiteSpace(question) || question.Length > 1000) throw new BusinessRuleException("Soru 3-1000 karakter olmalı.");
        var r = await ai.AnalyticsAskAsync(question.Trim(), ct);
        audit.Add(currentUser.UserId!.Value, "analytics.ask", question,
            new LlmUsage(r.Usage.Model, r.Usage.Provider, r.Usage.InputTokens, r.Usage.OutputTokens, r.LatencyMs, r.Usage.CostUsd),
            toolCalls: new { sql = r.Sql, rows = r.RowCount, error = r.Error });
        await db.SaveChangesAsync(ct);
        return r;
    }

    public Task<JsonElement> TrendsAsync(int months, CancellationToken ct)
    {
        EnsureManager();
        return ai.GetAsync($"/analytics/trends?months={Math.Clamp(months, 3, 24)}", ct);
    }

    public Task<JsonElement> ClustersAsync(int months, CancellationToken ct)
    {
        EnsureManager();
        return ai.GetAsync($"/analytics/clusters?months={Math.Clamp(months, 1, 36)}", ct);
    }

    private void EnsureManager()
    {
        if (!currentUser.IsInRole(AppRoles.SshManager) && !currentUser.IsInRole(AppRoles.SystemAdmin))
            throw new ForbiddenException("Yönetici analizi yalnızca yöneticilere açık.");
    }
}
