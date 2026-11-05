using Isbilir.API.Infrastructure;
using Microsoft.AspNetCore.RateLimiting;
using Isbilir.Application.Features.ServiceReports;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>Sesli servis raporu: taslak (kaydetmez) ve teknisyen onayıyla kayıt.</summary>
[ApiController]
[Route("api/service-reports")]
[Produces("application/json")]
public class ServiceReportsController(IServiceReportService reports) : ControllerBase
{
    /// <summary>Ses kaydı (audio) ya da metin (transcript) ile form taslağı. multipart/form-data.</summary>
    [HttpPost("draft")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    [RequestSizeLimit(12 * 1024 * 1024)]
    public async Task<ActionResult<ServiceReportDraftDto>> Draft([FromForm] int ticketId, [FromForm] string? transcript,
        IFormFile? audio, CancellationToken ct)
    {
        byte[]? bytes = null;
        if (audio is { Length: > 0 })
        {
            using var ms = new MemoryStream();
            await audio.CopyToAsync(ms, ct);
            bytes = ms.ToArray();
        }
        return Ok(await reports.DraftAsync(ticketId, transcript, bytes, audio?.ContentType, ct));
    }

    /// <summary>Onaylanmış formu servis kaydı olarak kaydeder.</summary>
    [HttpPost]
    public async Task<ActionResult<object>> Submit(SubmitServiceReportRequest request, CancellationToken ct) =>
        Ok(new { serviceRecordId = await reports.SubmitAsync(request, ct) });
}
