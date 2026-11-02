namespace Isbilir.Domain.Entities;

public class ServiceRecord
{
    public int Id { get; set; }

    public int TicketId { get; set; }
    public Ticket Ticket { get; set; } = null!;
    public string SerialNo { get; set; } = null!;
    public Machine Machine { get; set; } = null!;

    public Guid TechnicianId { get; set; }
    public AppUser Technician { get; set; } = null!;

    public string Symptom { get; set; } = null!;
    public string? ErrorCode { get; set; }
    public string? Diagnosis { get; set; }
    public string? ActionTaken { get; set; }

    public int? DurationMin { get; set; }
    public bool? FirstTimeFix { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime? ClosedAt { get; set; }        

    public ICollection<ServiceRecordPart> Parts { get; set; } = new List<ServiceRecordPart>();
    public ICollection<WarrantyClaim> WarrantyClaims { get; set; } = new List<WarrantyClaim>();
}
