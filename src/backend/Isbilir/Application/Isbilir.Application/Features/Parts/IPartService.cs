namespace Isbilir.Application.Features.Parts;

public interface IPartService
{
    Task<PartDto?> GetByPartNoAsync(string partNo, CancellationToken ct);
    Task<IReadOnlyList<PartDto>> SearchAsync(PartSearch search, CancellationToken ct);
}
