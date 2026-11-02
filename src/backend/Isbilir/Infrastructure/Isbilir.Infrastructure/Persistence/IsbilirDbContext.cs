using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Infrastructure.Persistence;

public class IsbilirDbContext : DbContext
{
    public IsbilirDbContext(DbContextOptions<IsbilirDbContext> options) : base(options)
    {
    }

    public DbSet<Dealer> Dealers => Set<Dealer>();
    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<MachineModel> MachineModels => Set<MachineModel>();
    public DbSet<Machine> Machines => Set<Machine>();
    public DbSet<ErrorCode> ErrorCodes => Set<ErrorCode>();
    public DbSet<Part> Parts => Set<Part>();
    public DbSet<AppUser> Users => Set<AppUser>();
    public DbSet<Ticket> Tickets => Set<Ticket>();
    public DbSet<ServiceRecord> ServiceRecords => Set<ServiceRecord>();
    public DbSet<ServiceRecordPart> ServiceRecordParts => Set<ServiceRecordPart>();
    public DbSet<WarrantyClaim> WarrantyClaims => Set<WarrantyClaim>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(IsbilirDbContext).Assembly);
    }
}
