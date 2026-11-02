using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class WarrantyClaim
{
    public int Id { get; set; }

    public string SerialNo { get; set; } = null!;
    public Machine Machine { get; set; } = null!;

    public int ServiceRecordId { get; set; }
    public ServiceRecord ServiceRecord { get; set; } = null!;

    // AI önerisi: sadece öneri, karar değil.
    public WarrantyDecision? AiSuggestion { get; set; }
    public string? AiReasoning { get; set; }

    // İnsan kararı: garanti uzmanı verene kadar boş.
    public WarrantyDecision? Decision { get; set; }
    public Guid? DecidedById { get; set; }
    public AppUser? DecidedBy { get; set; }
    public DateTime? DecidedAt { get; set; }

    public DateTime CreatedAt { get; set; }
}
