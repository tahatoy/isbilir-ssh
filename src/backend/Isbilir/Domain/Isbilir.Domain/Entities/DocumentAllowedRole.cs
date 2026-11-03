using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class DocumentAllowedRole
{
    public int DocumentId { get; set; }
    public Document Document { get; set; } = null!;

    public UserRole Role { get; set; }
}
