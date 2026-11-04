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

    /// <summary>İsteğin ham erişim token'ı. Agent'ın kullanıcı adına API çağırabilmesi için AI servisine iletilir.</summary>
    string? AccessToken { get; }

    /// <summary>AI servisine iletilen tek rol. Bayi kullanıcısı her zaman bayi rolüyle temsil edilir (en kısıtlı
    /// rol kazanır, veri sızmasın); diğerlerinde en yetkili rol seçilir.</summary>
    string PrimaryRole => IsDealerUser
        ? AppRoles.DealerTechnician
        : AppRoles.All.FirstOrDefault(IsInRole) ?? AppRoles.CustomerRep;
}
