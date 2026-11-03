
using Isbilir.Application.Features.ErrorCodes;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/models/{modelCode}/error-codes")]
[Produces("application/json")]
public class ErrorCodesController(IErrorCodeService errorCodeService) : ControllerBase
{
    /// <summary>Bir modelin tüm hata kodları.</summary>
    [HttpGet]
    [ProducesResponseType<IReadOnlyList<ErrorCodeDto>>(StatusCodes.Status200OK)]
    public async Task<ActionResult<IReadOnlyList<ErrorCodeDto>>> ListByModel(string modelCode, CancellationToken ct)
    {
        return Ok(await errorCodeService.ListByModelAsync(modelCode, ct));
    }

    /// <summary>Tek bir hata kodunun açıklaması ve önem derecesi.</summary>
    [HttpGet("{code}")]
    [ProducesResponseType<ErrorCodeDto>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<ErrorCodeDto>> Get(string modelCode, string code, CancellationToken ct)
    {
        var errorCode = await errorCodeService.GetAsync(modelCode, code, ct);
        return errorCode is null ? NotFound() : Ok(errorCode);
    }
}
