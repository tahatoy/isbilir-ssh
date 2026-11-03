namespace Isbilir.Application.Features.ErrorCodes;

public interface IErrorCodeService
{
    Task<ErrorCodeDto?> GetAsync(string modelCode, string code, CancellationToken ct);
    Task<IReadOnlyList<ErrorCodeDto>> ListByModelAsync(string modelCode, CancellationToken ct);
}
