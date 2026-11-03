namespace Isbilir.Application.Features.Users;

public interface IUserService
{
    Task<MeDto?> GetCurrentAsync(CancellationToken ct);
}
