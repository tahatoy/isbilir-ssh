using Isbilir.Application.Common.Auditing;
using Isbilir.Application.Features.Analytics;
using Isbilir.Application.Features.Approvals;
using Isbilir.Application.Features.Dashboard;
using Isbilir.Application.Features.ServiceReports;
using Isbilir.Application.Features.Assistant;
using Isbilir.Application.Features.ErrorCodes;
using Isbilir.Application.Features.Machines;
using Isbilir.Application.Features.Parts;
using Isbilir.Application.Features.Reports;
using Isbilir.Application.Features.Tickets;
using Isbilir.Application.Features.Users;
using Isbilir.Application.Features.WarrantyClaims;
using Microsoft.Extensions.DependencyInjection;

namespace Isbilir.Application;

public static class DependencyInjection
{
    public static IServiceCollection AddApplication(this IServiceCollection services)
    {
        services.AddScoped<IMachineService, MachineService>();
        services.AddScoped<IPartService, PartService>();
        services.AddScoped<IErrorCodeService, ErrorCodeService>();
        services.AddScoped<IUserService, UserService>();
        services.AddScoped<ITicketService, TicketService>();
        services.AddScoped<IApprovalService, ApprovalService>();
        services.AddScoped<IWarrantyService, WarrantyService>();
        services.AddScoped<IAssistantService, AssistantService>();
        services.AddScoped<IReportService, ReportService>();
        services.AddScoped<IServiceReportService, ServiceReportService>();
        services.AddScoped<IAnalyticsService, AnalyticsService>();
        services.AddScoped<IDashboardService, DashboardService>();
        services.AddScoped<Common.Ai.IAiBudget, Common.Ai.AiBudget>();
        services.AddScoped<AuditWriter>();
        return services;
    }
}
