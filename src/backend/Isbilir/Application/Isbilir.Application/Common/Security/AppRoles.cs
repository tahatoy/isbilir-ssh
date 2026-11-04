using Isbilir.Domain.Enums;

namespace Isbilir.Application.Common.Security;

// Keycloak realm rolleri. Adlar UserRole enum'u ile birebir aynıdır.
public static class AppRoles
{
    public const string CustomerRep = nameof(UserRole.CustomerRep);
    public const string FieldTechnician = nameof(UserRole.FieldTechnician);
    public const string DealerTechnician = nameof(UserRole.DealerTechnician);
    public const string WarrantySpecialist = nameof(UserRole.WarrantySpecialist);
    public const string SshManager = nameof(UserRole.SshManager);
    public const string SystemAdmin = nameof(UserRole.SystemAdmin);

    /// <summary>Yetkiden kısıtlıya doğru sıralı (PrimaryRole seçiminde kullanılır).</summary>
    public static readonly string[] All =
        [SystemAdmin, SshManager, WarrantySpecialist, FieldTechnician, CustomerRep, DealerTechnician];
}

// Uygulamanın token'a eklediği claim adları.
public static class AppClaims
{
    public const string Subject = "sub";
    public const string Role = "role";
    public const string AppUser = "isbilir_user";     // Kullanıcı Users tablosunda kayıtlı
    public const string DealerId = "isbilir_dealer_id";
}
