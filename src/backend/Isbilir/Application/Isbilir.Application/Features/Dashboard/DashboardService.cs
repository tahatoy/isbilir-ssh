using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Isbilir.Application.Features.Approvals;
using Isbilir.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Dashboard;

public record DashboardDto(
    DateTime GeneratedAt,
    DashboardKpis Kpis,
    IReadOnlyList<DayCount> TicketsPerDay,
    IReadOnlyList<NameCount> OpenByCategory,
    IReadOnlyList<NameCount> TopErrorCodes,
    IReadOnlyList<RecentTicket> RecentTickets,
    IReadOnlyList<PendingApproval> PendingApprovals);

public record DashboardKpis(
    int OpenTickets, int UrgentOpen, int Unclassified, int NewLast7Days,
    int PendingApprovals, int PendingWarranty,
    double? FirstTimeFixRate, double? AvgDurationMin, int ServiceRecords30d,
    decimal? AiCostUsd30d, int? AiCalls30d);

public record DayCount(DateOnly Day, int Count);
public record NameCount(string Name, int Count);
public record RecentTicket(int Id, DateTime CreatedAt, string CustomerTitle, string? SerialNo, string? Priority, string Status, string Preview);
public record PendingApproval(int Id, string Type, string Summary, DateTime CreatedAt);

public interface IDashboardService
{
    Task<DashboardDto> GetAsync(CancellationToken ct);
}

/// <summary>
/// Ana panel. Bütün sayılar kullanıcının veri kapsamıyla (bayi kullanıcısı yalnızca kendi bayisi) hesaplanır;
/// AI maliyeti yalnızca yöneticilere gösterilir.
/// </summary>
public class DashboardService(IApplicationDbContext db, ICurrentUser user, TimeProvider clock) : IDashboardService
{
    private static readonly TicketStatus[] OpenStatuses =
        [TicketStatus.New, TicketStatus.Classified, TicketStatus.Assigned, TicketStatus.InProgress];

    public async Task<DashboardDto> GetAsync(CancellationToken ct)
    {
        var now = clock.GetUtcNow().UtcDateTime;
        var since30 = now.Date.AddDays(-29);
        var tickets = db.Tickets.AsNoTracking().VisibleTo(user);
        var open = tickets.Where(t => OpenStatuses.Contains(t.Status));

        var openCount = await open.CountAsync(ct);
        var urgent = await open.CountAsync(t => t.Priority == TicketPriority.Urgent || t.Priority == TicketPriority.High, ct);
        var unclassified = await open.CountAsync(t => t.Category == null, ct);
        var new7 = await tickets.CountAsync(t => t.CreatedAt >= now.AddDays(-7), ct);

        var userId = user.UserId ?? Guid.Empty;
        var decidable = ApprovalPolicy.DecidableTypes(user);
        var approvals = db.ApprovalRequests.AsNoTracking()
            .Where(a => a.Status == ApprovalStatus.Pending && (decidable.Contains(a.Type) || a.RequestedById == userId));
        var pendingApprovals = await approvals.CountAsync(ct);
        var pendingWarranty = await db.WarrantyClaims.AsNoTracking().VisibleTo(user).CountAsync(w => w.Decision == null, ct);

        var records = db.ServiceRecords.AsNoTracking().Where(r => r.CreatedAt >= since30);
        if (user.IsDealerUser)
        {
            var dealerId = user.DealerId ?? -1;
            records = records.Where(r => r.Machine.Customer.DealerId == dealerId);
        }
        var recordStats = await records.GroupBy(_ => 1).Select(g => new
        {
            Count = g.Count(),
            Ftf = g.Average(r => r.FirstTimeFix == null ? (double?)null : r.FirstTimeFix == true ? 1.0 : 0.0),
            Dur = g.Average(r => (double?)r.DurationMin),
        }).FirstOrDefaultAsync(ct);

        decimal? aiCost = null;
        int? aiCalls = null;
        if (user.IsInRole(AppRoles.SshManager) || user.IsInRole(AppRoles.SystemAdmin))
        {
            var ai = await db.AuditLogs.AsNoTracking().Where(a => a.CreatedAt >= since30)
                .GroupBy(_ => 1).Select(g => new { Cost = g.Sum(a => a.CostUsd), Calls = g.Count() }).FirstOrDefaultAsync(ct);
            aiCost = ai?.Cost ?? 0; aiCalls = ai?.Calls ?? 0;
        }

        var perDayRaw = await tickets.Where(t => t.CreatedAt >= since30)
            .GroupBy(t => t.CreatedAt.Date).Select(g => new { Day = g.Key, Count = g.Count() }).ToListAsync(ct);
        var perDay = Enumerable.Range(0, 30).Select(i => since30.AddDays(i))
            .Select(d => new DayCount(DateOnly.FromDateTime(d), perDayRaw.FirstOrDefault(x => x.Day == d)?.Count ?? 0)).ToList();

        var byCategory = (await open.GroupBy(t => t.Category).Select(g => new { g.Key, Count = g.Count() }).ToListAsync(ct))
            .Select(x => new NameCount(x.Key?.ToString() ?? "Unclassified", x.Count)).OrderByDescending(x => x.Count).ToList();

        var since90 = now.AddDays(-90);
        var codes = db.ServiceRecords.AsNoTracking().Where(r => r.CreatedAt >= since90 && r.ErrorCode != null);
        if (user.IsDealerUser) { var d = user.DealerId ?? -1; codes = codes.Where(r => r.Machine.Customer.DealerId == d); }
        var topCodes = (await codes.GroupBy(r => r.ErrorCode!).Select(g => new { g.Key, Count = g.Count() })
                .OrderByDescending(x => x.Count).Take(6).ToListAsync(ct))
            .Select(x => new NameCount(x.Key, x.Count)).ToList();

        var recent = (await open.OrderByDescending(t => t.Priority).ThenByDescending(t => t.CreatedAt).Take(7)
                .Select(t => new { t.Id, t.CreatedAt, t.Customer.Title, t.SerialNo, t.Priority, t.Status, t.RawText }).ToListAsync(ct))
            .Select(t => new RecentTicket(t.Id, t.CreatedAt, t.Title, t.SerialNo, t.Priority?.ToString(), t.Status.ToString(),
                t.RawText.Length > 110 ? t.RawText[..110] + "…" : t.RawText)).ToList();

        var pendingList = (await approvals.OrderByDescending(a => a.CreatedAt).Take(5)
                .Select(a => new { a.Id, a.Type, a.Summary, a.CreatedAt }).ToListAsync(ct))
            .Select(a => new PendingApproval(a.Id, a.Type.ToString(), a.Summary, a.CreatedAt)).ToList();

        return new DashboardDto(now,
            new DashboardKpis(openCount, urgent, unclassified, new7, pendingApprovals, pendingWarranty,
                recordStats?.Ftf is double f ? Math.Round(f, 3) : null, recordStats?.Dur is double du ? Math.Round(du) : null,
                recordStats?.Count ?? 0, aiCost, aiCalls),
            perDay, byCategory, topCodes, recent, pendingList);
    }
}
