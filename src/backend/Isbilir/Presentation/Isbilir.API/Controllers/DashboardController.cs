using Isbilir.Application.Features.Dashboard;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>Ana panel: kullanıcının kapsamındaki açık işler, onaylar, servis performansı ve (yöneticiye) AI maliyeti.</summary>
[ApiController]
[Route("api/dashboard")]
[Produces("application/json")]
public class DashboardController(IDashboardService dashboard) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<DashboardDto>> Get(CancellationToken ct) => Ok(await dashboard.GetAsync(ct));
}
