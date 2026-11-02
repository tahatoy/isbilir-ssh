namespace Isbilir.Domain.Entities;

// Açık ara tablo: Qty gibi ek bir alanı olduğu için EF'e bırakılmadı.
public class ServiceRecordPart
{
    public int ServiceRecordId { get; set; }
    public ServiceRecord ServiceRecord { get; set; } = null!;

    public string PartNo { get; set; } = null!;
    public Part Part { get; set; } = null!;

    public int Qty { get; set; }
}
