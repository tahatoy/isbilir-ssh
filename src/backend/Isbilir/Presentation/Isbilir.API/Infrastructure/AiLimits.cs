using System.Globalization;
using System.Threading.RateLimiting;
using Isbilir.Application.Common.Ai;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;

namespace Isbilir.API.Infrastructure;

/// <summary>
/// AI çağrısı yapan uçların iki koruması:
/// 1. İstek sıklığı: kullanıcı başına dakikada N istek (AI_RATE_PER_MINUTE). Aşılırsa 429.
/// 2. Günlük bütçe: kullanıcı ve sistem için USD limiti (audit log'daki maliyetlerden). Aşılırsa 429.
/// Geliştirmede varsayılan 0 = kapalı (değerlendirme betikleri yüzlerce çağrı yapar); demo ortamında .env ile açılır.
/// Uçlara [AiBudget] ve [EnableRateLimiting(AiLimits.RatePolicy)] eklenir.
/// </summary>
public static class AiLimits
{
    public const string RatePolicy = "ai";

    public static IServiceCollection AddAiLimits(this IServiceCollection services, IConfiguration config)
    {
        static decimal Dec(string? v, decimal d) => decimal.TryParse(v, CultureInfo.InvariantCulture, out var x) ? x : d;
        services.AddSingleton(new AiBudgetOptions(Dec(config["AI_BUDGET_USER_DAILY_USD"], 0m), Dec(config["AI_BUDGET_GLOBAL_DAILY_USD"], 0m)));
        var perMinute = int.TryParse(config["AI_RATE_PER_MINUTE"], out var n) ? n : 0;

        services.AddRateLimiter(o =>
        {
            o.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
            o.AddPolicy(RatePolicy, ctx => perMinute <= 0 ? RateLimitPartition.GetNoLimiter("off") : RateLimitPartition.GetFixedWindowLimiter(
                ctx.User.FindFirst("sub")?.Value ?? ctx.Connection.RemoteIpAddress?.ToString() ?? "anon",
                _ => new FixedWindowRateLimiterOptions { PermitLimit = perMinute, Window = TimeSpan.FromMinutes(1), QueueLimit = 0 }));
            o.OnRejected = async (ctx, ct) =>
            {
                ctx.HttpContext.Response.ContentType = "application/problem+json";
                await ctx.HttpContext.Response.WriteAsJsonAsync(new ProblemDetails
                {
                    Status = 429, Title = "Çok fazla istek",
                    Detail = $"AI uçları kullanıcı başına dakikada {perMinute} istekle sınırlı. Biraz bekleyip tekrar deneyin.",
                }, ct);
            };
        });
        return services;
    }
}

/// <summary>Uç AI kullanır: çalışmadan önce günlük bütçe kontrol edilir. Sıklık sınırı için yanına
/// [EnableRateLimiting(AiLimits.RatePolicy)] eklenir.</summary>
[AttributeUsage(AttributeTargets.Method | AttributeTargets.Class)]
public sealed class AiBudgetAttribute() : TypeFilterAttribute(typeof(AiBudgetFilter));

public sealed class AiBudgetFilter(IAiBudget budget) : IAsyncActionFilter
{
    public async Task OnActionExecutionAsync(ActionExecutingContext context, ActionExecutionDelegate next)
    {
        await budget.EnsureAsync(context.HttpContext.RequestAborted);
        await next();
    }
}
