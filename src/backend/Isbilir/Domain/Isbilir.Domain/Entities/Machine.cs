namespace Isbilir.Domain.Entities;

public class Machine
{
    public string SerialNo { get; set; } = null!;  

    public int ModelId { get; set; }
    public MachineModel Model { get; set; } = null!;

    public int CustomerId { get; set; }
    public Customer Customer { get; set; } = null!;

    public DateOnly SoldAt { get; set; }           
    public DateOnly? InstalledAt { get; set; }   
    public string ProductionBatch { get; set; } = null!;

    public ICollection<Ticket> Tickets { get; set; } = new List<Ticket>();
    public ICollection<ServiceRecord> ServiceRecords { get; set; } = new List<ServiceRecord>();
    public ICollection<WarrantyClaim> WarrantyClaims { get; set; } = new List<WarrantyClaim>();
}
