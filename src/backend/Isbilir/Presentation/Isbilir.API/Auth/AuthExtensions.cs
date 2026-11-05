using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Authorization;
using Microsoft.IdentityModel.Tokens;

namespace Isbilir.API.Auth;

public static class AuthExtensions
{
    public static IServiceCollection AddKeycloakAuth(this IServiceCollection services, IConfiguration configuration,
        IHostEnvironment environment)
    {
        var authority = configuration["Keycloak:Authority"]
            ?? throw new InvalidOperationException("Keycloak:Authority tanımlı değil.");
        var audience = configuration["Keycloak:Audience"]
            ?? throw new InvalidOperationException("Keycloak:Audience tanımlı değil.");

        services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
            .AddJwtBearer(options =>
            {
                // İmzayı doğrulamak için gereken anahtarlar Keycloak'tan otomatik alınır (OpenID Connect discovery).
                options.Authority = authority;
                options.Audience = audience;
                // Anahtarların okunduğu adres token'daki issuer'dan farklı olabilir: Docker'da API Keycloak'a iç ağdan
                // (http://keycloak:8080) gider, tarayıcı ise dış adresi (issuer) görür. Yerelde "localhost" Windows'ta önce
                // IPv6 denediği için Docker'daki Keycloak'a ilk bağlantı ~20 sn sürüyor; 127.0.0.1 kullanılır.
                var metadata = configuration["Keycloak:MetadataAddress"];
                if (string.IsNullOrWhiteSpace(metadata) && authority.Contains("://localhost", StringComparison.OrdinalIgnoreCase))
                    metadata = authority.Replace("://localhost", "://127.0.0.1", StringComparison.OrdinalIgnoreCase);
                if (!string.IsNullOrWhiteSpace(metadata))
                    options.MetadataAddress = metadata.TrimEnd('/') + "/.well-known/openid-configuration";
                options.RequireHttpsMetadata = !environment.IsDevelopment();
                options.MapInboundClaims = false;   // "sub", "role" gibi claim adları olduğu gibi kalsın
                options.TokenValidationParameters = new TokenValidationParameters
                {
                    ValidateIssuer = true,
                    ValidIssuer = authority.TrimEnd('/'),
                    ValidateAudience = true,
                    ValidateLifetime = true,
                    NameClaimType = "preferred_username",
                    RoleClaimType = AppClaims.Role,
                };
            });

        // Varsayılan politika: [AllowAnonymous] olmayan her endpoint, geçerli token ve
        // Users tablosunda kayıtlı bir kullanıcı ister.
        services.AddAuthorizationBuilder()
            .SetFallbackPolicy(new AuthorizationPolicyBuilder()
                .RequireAuthenticatedUser()
                .RequireClaim(AppClaims.AppUser)
                .Build());

        services.AddMemoryCache();
        services.AddHttpContextAccessor();
        services.AddScoped<IClaimsTransformation, KeycloakClaimsTransformation>();
        services.AddScoped<ICurrentUser, CurrentUser>();
        return services;
    }
}
