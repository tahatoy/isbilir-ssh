using Isbilir.Application.Features.Parts;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/parts")]
[Produces("application/json")]
public class PartsController(IPartService partService) : ControllerBase
{
    /// <summary>Parça arama: modele uyumlu, ada veya numaraya göre, sadece stoktakiler.</summary>
    [HttpGet]
    [ProducesResponseType<IReadOnlyList<PartDto>>(StatusCodes.Status200OK)]
    public async Task<ActionResult<IReadOnlyList<PartDto>>> Search(
        [FromQuery] string? modelCode, [FromQuery] string? q, [FromQuery] bool inStockOnly = false,
        CancellationToken ct = default)
    {
        return Ok(await partService.SearchAsync(new PartSearch(modelCode, q, inStockOnly), ct));
    }

    /// <summary>Parça bilgisi, stok durumu ve uyumlu modeller.</summary>
    [HttpGet("{partNo}")]
    [ProducesResponseType<PartDto>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<PartDto>> GetByPartNo(string partNo, CancellationToken ct)
    {
        var part = await partService.GetByPartNoAsync(partNo, ct);
        return part is null ? NotFound() : Ok(part);
    }
}
