using Isbilir.Application.Common.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Users;

public class UserService(IApplicationDbContext db, ICurrentUser currentUser) : IUserService
{
    public async Task<MeDto?> GetCurrentAsync(CancellationToken ct)
    {
        if (currentUser.UserId is not Guid userId) return null;

        var user = await db.Users.AsNoTracking()
            .Where(u => u.Id == userId)
            .Select(u => new { u.FullName, Role = u.Role.ToString(), u.DealerId, DealerName = u.Dealer!.Name, u.Department })
            .FirstOrDefaultAsync(ct);

        if (user is null) return null;

        return new MeDto(userId, currentUser.Username, user.FullName, user.Role, currentUser.Roles,
            user.DealerId, user.DealerId is null ? null : user.DealerName, user.Department, currentUser.IsDealerUser);
    }
}
