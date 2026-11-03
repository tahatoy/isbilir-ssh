namespace Isbilir.Application.Features.Machines;

public interface IMachineService
{
    Task<MachineDetailDto?> GetBySerialNoAsync(string serialNo, CancellationToken ct);

    /// <summary>Makinanın servis geçmişi, en yeniden eskiye. Makina yoksa null döner.</summary>
    Task<IReadOnlyList<ServiceHistoryItemDto>?> GetServiceHistoryAsync(string serialNo, int take, CancellationToken ct);
}
