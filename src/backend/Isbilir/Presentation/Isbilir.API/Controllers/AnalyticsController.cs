using Isbilir.API.Infrastructure;
using Microsoft.AspNetCore.RateLimiting;
using System.Text.Json;
using Isbilir.Application.Common.Ai;
using Isbilir.Application.Features.Analytics;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>Yönetici analizi: doğal dilde soru (text-to-SQL), trend uyarıları ve arıza kümeleri.</summary>
[ApiController]
[Route("api/analytics")]
[Produces("application/json")]
public class AnalyticsController(IAnalyticsService analytics) : ControllerBase
{
    public record AskRequest(string Question);

    [HttpPost("ask")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<AnalyticsAiResult>> Ask(AskRequest request, CancellationToken ct) =>
        Ok(await analytics.AskAsync(request.Question, ct));

    [HttpGet("trends")]
    public async Task<ActionResult<JsonElement>> Trends([FromQuery] int months = 8, CancellationToken ct = default) =>
        Ok(await analytics.TrendsAsync(months, ct));

    [HttpGet("clusters")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<JsonElement>> Clusters([FromQuery] int months = 12, CancellationToken ct = default) =>
        Ok(await analytics.ClustersAsync(months, ct));
}
