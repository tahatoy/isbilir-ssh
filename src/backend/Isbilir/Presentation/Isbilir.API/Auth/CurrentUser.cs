using System.Security.Claims;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;

namespace Isbilir.API.Auth;

public class CurrentUser(IHttpContextAccessor accessor) : ICurrentUser
{
    private ClaimsPrincipal? Principal => accessor.HttpContext?.User;

    public Guid? UserId =>
        Guid.TryParse(Principal?.FindFirst(AppClaims.Subject)?.Value, out var id) ? id : null;

    public string? Username => Principal?.Identity?.Name;

    public int? DealerId =>
        int.TryParse(Principal?.FindFirst(AppClaims.DealerId)?.Value, out var dealerId) ? dealerId : null;

    public IReadOnlyList<string> Roles =>
        Principal?.FindAll(AppClaims.Role).Select(c => c.Value).Distinct().ToList() ?? [];

    public bool IsInRole(string role) => Principal?.IsInRole(role) ?? false;

    public string? AccessToken
    {
        get
        {
            var header = accessor.HttpContext?.Request.Headers.Authorization.ToString();
            return header is not null && header.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)
                ? header["Bearer ".Length..].Trim()
                : null;
        }
    }
}
