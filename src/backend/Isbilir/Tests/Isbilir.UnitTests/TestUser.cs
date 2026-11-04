using Isbilir.Application.Common.Interfaces;

namespace Isbilir.UnitTests;

/// <summary>Testler için sahte kullanıcı (ICurrentUser).</summary>
public sealed class TestUser(Guid id, int? dealerId, params string[] roles) : ICurrentUser
{
    public Guid? UserId => id;
    public string? Username => "test";
    public int? DealerId => dealerId;
    public IReadOnlyList<string> Roles => roles;
    public bool IsInRole(string role) => roles.Contains(role);
    public string? AccessToken => null;
}
