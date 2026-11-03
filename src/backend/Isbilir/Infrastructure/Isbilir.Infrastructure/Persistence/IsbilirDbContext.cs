using Isbilir.Application.Common.Interfaces;
using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Infrastructure.Persistence;

public class IsbilirDbContext : DbContext, IApplicationDbContext
{
    public IsbilirDbContext(DbContextOptions<IsbilirDbContext> options) : base(options)
    {
    }

    // Ana veri
    public DbSet<Dealer> Dealers => Set<Dealer>();
    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<MachineModel> MachineModels => Set<MachineModel>();
    public DbSet<Machine> Machines => Set<Machine>();
    public DbSet<ErrorCode> ErrorCodes => Set<ErrorCode>();
    public DbSet<Part> Parts => Set<Part>();

    // Operasyon
    public DbSet<AppUser> Users => Set<AppUser>();
    public DbSet<Ticket> Tickets => Set<Ticket>();
    public DbSet<ServiceRecord> ServiceRecords => Set<ServiceRecord>();
    public DbSet<ServiceRecordPart> ServiceRecordParts => Set<ServiceRecordPart>();
    public DbSet<WarrantyClaim> WarrantyClaims => Set<WarrantyClaim>();

    // Kontrol
    public DbSet<ApprovalRequest> ApprovalRequests => Set<ApprovalRequest>();
    public DbSet<AuditLog> AuditLogs => Set<AuditLog>();

    // Bilgi (RAG)
    public DbSet<Document> Documents => Set<Document>();
    public DbSet<DocumentAllowedRole> DocumentAllowedRoles => Set<DocumentAllowedRole>();
    public DbSet<DocumentChunk> DocumentChunks => Set<DocumentChunk>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        // Configurations klasöründeki tüm IEntityTypeConfiguration sınıflarını uygular.
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(IsbilirDbContext).Assembly);
    }

    public override int SaveChanges(bool acceptAllChangesOnSuccess)
    {
        EnsureAuditLogIsAppendOnly();
        return base.SaveChanges(acceptAllChangesOnSuccess);
    }

    public override Task<int> SaveChangesAsync(bool acceptAllChangesOnSuccess, CancellationToken cancellationToken = default)
    {
        EnsureAuditLogIsAppendOnly();
        return base.SaveChangesAsync(acceptAllChangesOnSuccess, cancellationToken);
    }

    // Audit log'a yalnızca ekleme yapılabilir. Güncelleme veya silme denemesi hata verir.
    private void EnsureAuditLogIsAppendOnly()
    {
        var violation = ChangeTracker.Entries<AuditLog>()
            .Any(e => e.State is EntityState.Modified or EntityState.Deleted);

        if (violation)
        {
            throw new InvalidOperationException("Audit log kayıtları güncellenemez veya silinemez.");
        }
    }
}
