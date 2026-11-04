using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Reports;

public record AiUsageRow(string Department, string Action, int Calls, decimal CostUsd, decimal CostPerCallUsd,
    long InputTokens, long OutputTokens, int P50LatencyMs, int P95LatencyMs);

public record AiUsageReportDto(DateTime From, DateTime To, int Calls, decimal CostUsd, int P95LatencyMs,
    IReadOnlyList<AiUsageRow> Rows);

public interface IReportService
{
    Task<AiUsageReportDto> AiUsageAsync(int days, CancellationToken ct);
}

/// <summary>
/// Departman ve işlem bazında AI maliyeti ve gecikmesi. Kaynak audit log olduğu için Langfuse kapalı olsa
/// bile rapor çalışır (Langfuse ayrıntılı iz için ikinci kaynak).
/// </summary>
public class ReportService(IApplicationDbContext db, ICurrentUser currentUser, TimeProvider clock) : IReportService
{
    public async Task<AiUsageReportDto> AiUsageAsync(int days, CancellationToken ct)
    {
        if (!currentUser.IsInRole(AppRoles.SshManager) && !currentUser.IsInRole(AppRoles.SystemAdmin))
            throw new ForbiddenException("Maliyet raporu yalnızca yöneticilere açık.");

        var to = clock.GetUtcNow().UtcDateTime;
        var from = to.AddDays(-Math.Clamp(days, 1, 365));
        var rows = await db.AuditLogs.AsNoTracking()
            .Where(a => a.CreatedAt >= from)
            .Select(a => new { Department = a.User.Department ?? (a.User.DealerId != null ? "Bayi" : "Diğer"),
                a.Action, a.CostUsd, a.InputTokens, a.OutputTokens, a.LatencyMs })
            .ToListAsync(ct);

        var grouped = rows.GroupBy(r => (r.Department, r.Action))
            .Select(g =>
            {
                var latencies = g.Select(x => x.LatencyMs).Order().ToList();
                var cost = g.Sum(x => x.CostUsd);
                return new AiUsageRow(g.Key.Department, g.Key.Action, g.Count(), Math.Round(cost, 6),
                    Math.Round(cost / g.Count(), 6), g.Sum(x => (long)x.InputTokens), g.Sum(x => (long)x.OutputTokens),
                    Percentile(latencies, 0.50), Percentile(latencies, 0.95));
            })
            .OrderByDescending(r => r.CostUsd).ToList();

        var all = rows.Select(r => r.LatencyMs).Order().ToList();
        return new AiUsageReportDto(from, to, rows.Count, Math.Round(rows.Sum(r => r.CostUsd), 6), Percentile(all, 0.95), grouped);
    }

    private static int Percentile(List<int> sorted, double p) =>
        sorted.Count == 0 ? 0 : sorted[Math.Min(sorted.Count - 1, (int)Math.Ceiling(p * sorted.Count) - 1)];
}
