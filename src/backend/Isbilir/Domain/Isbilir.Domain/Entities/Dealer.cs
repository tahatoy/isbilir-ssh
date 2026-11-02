namespace Isbilir.Domain.Entities;

public class Dealer
{
    public int Id { get; set; }
    public string Name { get; set; } = null!;
    public string Region { get; set; } = null!;

    public ICollection<Customer> Customers { get; set; } = new List<Customer>();

    public ICollection<AppUser> Users { get; set; } = new List<AppUser>();
}
