using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Common.Ai;

/// <summary>Günlük AI bütçesi (USD). Canlı demoda faturanın kontrolden çıkmaması için.</summary>
/// <remarks>0 = limit yok. Değerler API'de ortam değişkenlerinden okunur (AI_BUDGET_USER_DAILY_USD, AI_BUDGET_GLOBAL_DAILY_USD).</remarks>
public record AiBudgetOptions(decimal PerUserDailyUsd, decimal GlobalDailyUsd);

/// <summary>Saf karar fonksiyonu (birim testli): harcanan tutarlara göre isteğe izin verilir mi?</summary>
public static class AiBudgetPolicy
{
    public static string? Check(decimal userSpentToday, decimal globalSpentToday, AiBudgetOptions o)
    {
        if (o.GlobalDailyUsd > 0 && globalSpentToday >= o.GlobalDailyUsd)
            return $"Sistemin günlük AI bütçesi (${o.GlobalDailyUsd:0.00}) doldu. Yarın (UTC) yeniden açılır.";
        if (o.PerUserDailyUsd > 0 && userSpentToday >= o.PerUserDailyUsd)
            return $"Günlük kişisel AI bütçeniz (${o.PerUserDailyUsd:0.00}) doldu. Yarın (UTC) yeniden açılır.";
        return null;
    }
}

public interface IAiBudget
{
    /// <summary>Bütçe doluysa <see cref="QuotaExceededException"/> fırlatır. AI çağrısı yapan uçlardan önce çalışır.</summary>
    Task EnsureAsync(CancellationToken ct);
}

/// <summary>Harcamayı audit log'dan okur: her AI çağrısının maliyeti zaten oraya yazılıyor, ayrı sayaç gerekmez.</summary>
public class AiBudget(IApplicationDbContext db, ICurrentUser user, TimeProvider clock, AiBudgetOptions options) : IAiBudget
{
    public async Task EnsureAsync(CancellationToken ct)
    {
        var today = clock.GetUtcNow().UtcDateTime.Date;
        var logs = db.AuditLogs.AsNoTracking().Where(a => a.CreatedAt >= today);
        var global = await logs.SumAsync(a => (decimal?)a.CostUsd, ct) ?? 0;
        var mine = user.UserId is Guid id ? await logs.Where(a => a.UserId == id).SumAsync(a => (decimal?)a.CostUsd, ct) ?? 0 : 0;
        var reason = AiBudgetPolicy.Check(mine, global, options);
        if (reason is not null) throw new QuotaExceededException(reason);
    }
}
