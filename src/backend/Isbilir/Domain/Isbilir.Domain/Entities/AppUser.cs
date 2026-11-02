using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class AppUser
{
    public Guid Id { get; set; }                    // Keycloak "sub" değeri
    public string FullName { get; set; } = null!;
    public UserRole Role { get; set; }
    public string? Department { get; set; }

    public int? DealerId { get; set; }           
    public Dealer? Dealer { get; set; }

    public ICollection<ServiceRecord> ServiceRecords { get; set; } = new List<ServiceRecord>();
}
