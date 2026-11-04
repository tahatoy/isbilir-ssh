using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class ApprovalRequest
{
    public int Id { get; set; }
    public ApprovalType Type { get; set; }

    public string Summary { get; set; } = null!;        // Onay listesinde görünen kısa açıklama
    public string Payload { get; set; } = null!;          // İşlemin ayrıntıları (JSON)

    public ApprovalStatus Status { get; set; } = ApprovalStatus.Pending;

    public Guid RequestedById { get; set; }
    public AppUser RequestedBy { get; set; } = null!;
    public RequestSource RequestedVia { get; set; }

    public Guid? DecidedById { get; set; }
    public AppUser? DecidedBy { get; set; }
    public string? DecisionNote { get; set; }

    public DateTime CreatedAt { get; set; }
    public DateTime? DecidedAt { get; set; }
}
