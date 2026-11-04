using Isbilir.Application.Features.Reports;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/reports")]
[Produces("application/json")]
public class ReportsController(IReportService reports) : ControllerBase
{
    /// <summary>Departman ve işlem bazında AI kullanımı: çağrı sayısı, maliyet, p50/p95 gecikme.</summary>
    [HttpGet("ai-usage")]
    public async Task<ActionResult<AiUsageReportDto>> AiUsage([FromQuery] int days = 30, CancellationToken ct = default) =>
        Ok(await reports.AiUsageAsync(days, ct));
}
