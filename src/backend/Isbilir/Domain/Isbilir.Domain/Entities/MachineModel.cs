namespace Isbilir.Domain.Entities;

public class MachineModel
{
    public int Id { get; set; }
    public string Code { get; set; } = null!;     
    public string Name { get; set; } = null!;
    public string Category { get; set; } = null!;  
    public int WarrantyMonths { get; set; }

    public ICollection<Machine> Machines { get; set; } = new List<Machine>();
    public ICollection<ErrorCode> ErrorCodes { get; set; } = new List<ErrorCode>();
    public ICollection<Part> CompatibleParts { get; set; } = new List<Part>();
}
