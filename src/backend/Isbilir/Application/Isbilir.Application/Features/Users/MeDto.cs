namespace Isbilir.Application.Features.Users;

// Giriş yapan kullanıcının bilgileri. Arayüz menüleri ve testler için.
public record MeDto(
    Guid UserId,
    string? Username,
    string FullName,
    string Role,
    IReadOnlyList<string> TokenRoles,
    int? DealerId,
    string? DealerName,
    string? Department,
    bool IsDealerUser);
