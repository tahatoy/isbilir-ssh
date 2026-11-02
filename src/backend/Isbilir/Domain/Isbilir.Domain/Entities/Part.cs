namespace Isbilir.Domain.Entities;

public class Part
{
    public string PartNo { get; set; } = null!;    
    public string Name { get; set; } = null!;
    public decimal Price { get; set; }              
    public int StockQty { get; set; }

    public ICollection<MachineModel> CompatibleModels { get; set; } = new List<MachineModel>();
}
