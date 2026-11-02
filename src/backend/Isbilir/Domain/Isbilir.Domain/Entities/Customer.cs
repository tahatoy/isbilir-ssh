namespace Isbilir.Domain.Entities;

public class Customer
{
    public int Id { get; set; }
    public string Title { get; set; } = null!;
    public string TaxNo { get; set; } = null!;
    public string City { get; set; } = null!;

    // Kişisel veri: Faz 4'te LLM'e gitmeden önce maskelenecek.
    public string? PhoneNumber { get; set; }
    public string? Email { get; set; }

    public int DealerId { get; set; }
    public Dealer Dealer { get; set; } = null!;

    public ICollection<Machine> Machines { get; set; } = new List<Machine>();

    public ICollection<Ticket> Tickets { get; set; } = new List<Ticket>();
}
