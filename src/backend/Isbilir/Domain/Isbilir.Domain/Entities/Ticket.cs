using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class Ticket
{
    public int Id { get; set; }
    public TicketChannel Channel { get; set; }

    public int CustomerId { get; set; }
    public Customer Customer { get; set; } = null!;


    public string? SerialNo { get; set; }
    public Machine? Machine { get; set; }

    public string RawText { get; set; } = null!;


    public TicketCategory? Category { get; set; }
    public TicketPriority? Priority { get; set; }
    public string? AssignedTeam { get; set; }

    public TicketStatus Status { get; set; } = TicketStatus.New;
    public DateTime CreatedAt { get; set; }

    public ICollection<ServiceRecord> ServiceRecords { get; set; } = new List<ServiceRecord>();
}
