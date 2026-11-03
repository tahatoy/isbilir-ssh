using Isbilir.Application.Common.Security;

namespace Isbilir.Application.Common.Interfaces;

// İsteği yapan kullanıcı. Servisler yetki kararlarını bu arayüz üzerinden verir;
// HTTP'yi ya da token formatını bilmezler.
public interface ICurrentUser
{
    Guid? UserId { get; }
    string? Username { get; }
    int? DealerId { get; }
    IReadOnlyList<string> Roles { get; }
    bool IsInRole(string role);

    bool IsDealerUser => IsInRole(AppRoles.DealerTechnician);
}
