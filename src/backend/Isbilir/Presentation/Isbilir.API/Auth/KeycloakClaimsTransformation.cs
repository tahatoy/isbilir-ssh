using System.Security.Claims;
using System.Text.Json;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Microsoft.AspNetCore.Authentication;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Caching.Memory;

namespace Isbilir.API.Auth;

// Token doğrulandıktan sonra çalışır ve iki iş yapar:
// 1) Keycloak'ın realm_access.roles içine koyduğu rolleri ASP.NET'in anlayacağı "role" claim'lerine çevirir.
// 2) Kullanıcıyı Users tablosunda bulur ve bayi bilgisini ekler. Yetki için gereken iş verisinin
//    kaynağı Keycloak değil, uygulamanın kendi veritabanıdır.
public class KeycloakClaimsTransformation(IApplicationDbContext db, IMemoryCache cache) : IClaimsTransformation
{
    public async Task<ClaimsPrincipal> TransformAsync(ClaimsPrincipal principal)
    {
        if (principal.Identity is not ClaimsIdentity { IsAuthenticated: true } identity) return principal;
        if (identity.HasClaim(c => c.Type == AppClaims.AppUser)) return principal;   // Zaten işlendi

        if (!Guid.TryParse(identity.FindFirst(AppClaims.Subject)?.Value, out var userId)) return principal;

        var realmAccess = identity.FindFirst("realm_access")?.Value;
        if (!string.IsNullOrEmpty(realmAccess))
        {
            using var json = JsonDocument.Parse(realmAccess);
            if (json.RootElement.TryGetProperty("roles", out var roles))
            {
                foreach (var role in roles.EnumerateArray().Select(r => r.GetString()))
                {
                    if (role is not null && !identity.HasClaim(AppClaims.Role, role))
                        identity.AddClaim(new Claim(AppClaims.Role, role));
                }
            }
        }

        // Her istekte veritabanına gitmemek için kısa süreli önbellek.
        var user = await cache.GetOrCreateAsync($"app-user:{userId}", async entry =>
        {
            entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5);
            return await db.Users.AsNoTracking()
                .Where(u => u.Id == userId)
                .Select(u => new UserInfo(u.Role.ToString(), u.DealerId))
                .FirstOrDefaultAsync();
        });

        // Keycloak'ta olup Users tablosunda olmayan kullanıcı uygulamayı kullanamaz (yetkilendirme reddeder).
        if (user is null) return principal;

        identity.AddClaim(new Claim(AppClaims.AppUser, "true"));

        // Rolün asıl kaynağı uygulamanın veritabanı. Keycloak'taki rol eksik ya da farklı olsa bile
        // veri kapsamı (bayi filtresi) veritabanındaki role göre uygulanır.
        if (!identity.HasClaim(AppClaims.Role, user.Role))
            identity.AddClaim(new Claim(AppClaims.Role, user.Role));

        if (user.DealerId is int dealerId)
            identity.AddClaim(new Claim(AppClaims.DealerId, dealerId.ToString()));

        return principal;
    }

    private sealed record UserInfo(string Role, int? DealerId);
}
