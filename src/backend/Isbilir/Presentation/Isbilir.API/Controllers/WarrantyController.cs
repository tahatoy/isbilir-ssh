using Isbilir.API.Infrastructure;
using Microsoft.AspNetCore.RateLimiting;
using Isbilir.Application.Features.WarrantyClaims;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>Garanti talepleri: iki katmanlı ön değerlendirme (kural + LLM) ve uzman kararı.</summary>
[ApiController]
[Route("api/warranty-claims")]
[Produces("application/json")]
public class WarrantyController(IWarrantyService warranty) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<WarrantyClaimListItemDto>>> List(
        [FromQuery] bool pendingOnly = true, [FromQuery] int take = 50, CancellationToken ct = default) =>
        Ok(await warranty.ListAsync(pendingOnly, take, ct));

    [HttpGet("{id:int}")]
    public async Task<ActionResult<WarrantyClaimDetailDto>> Get(int id, CancellationToken ct) => Ok(await warranty.GetAsync(id, ct));

    /// <summary>Ön değerlendirme. save=false ise öneri kaydedilmez (değerlendirme seti).</summary>
    [HttpPost("{id:int}/assess")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<WarrantyAssessmentDto>> Assess(int id, [FromQuery] bool save = true, CancellationToken ct = default) =>
        Ok(await warranty.AssessAsync(id, save, ct));

    [HttpPost("{id:int}/decision")]
    public async Task<ActionResult<WarrantyClaimDetailDto>> Decide(int id, WarrantyDecisionRequest request, CancellationToken ct) =>
        Ok(await warranty.DecideAsync(id, request, ct));
}
