using Isbilir.Application.Features.Machines;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/machines")]
[Produces("application/json")]
public class MachinesController(IMachineService machineService) : ControllerBase
{
    /// <summary>Seri numarasına göre makina bilgisi ve garanti durumu.</summary>
    [HttpGet("{serialNo}")]
    [ProducesResponseType<MachineDetailDto>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<MachineDetailDto>> GetBySerialNo(string serialNo, CancellationToken ct)
    {
        var machine = await machineService.GetBySerialNoAsync(serialNo, ct);
        return machine is null ? NotFound() : Ok(machine);
    }

    /// <summary>Makinanın servis geçmişi (en yeniden eskiye, varsayılan 20 kayıt, en fazla 100).</summary>
    [HttpGet("{serialNo}/service-history")]
    [ProducesResponseType<IReadOnlyList<ServiceHistoryItemDto>>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<IReadOnlyList<ServiceHistoryItemDto>>> GetServiceHistory(
        string serialNo, [FromQuery] int take = 20, CancellationToken ct = default)
    {
        var history = await machineService.GetServiceHistoryAsync(serialNo, Math.Clamp(take, 1, 100), ct);
        return history is null ? NotFound() : Ok(history);
    }
}
