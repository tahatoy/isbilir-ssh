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
}
