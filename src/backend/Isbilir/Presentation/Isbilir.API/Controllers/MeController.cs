using Isbilir.Application.Features.Users;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/me")]
[Produces("application/json")]
public class MeController(IUserService userService) : ControllerBase
{
    /// <summary>Giriş yapan kullanıcı: kimlik, rol, token'daki roller ve bağlı olduğu bayi.</summary>
    [HttpGet]
    [ProducesResponseType<MeDto>(StatusCodes.Status200OK)]
    public async Task<ActionResult<MeDto>> Get(CancellationToken ct)
    {
        var me = await userService.GetCurrentAsync(ct);
        return me is null ? NotFound() : Ok(me);
    }
}
