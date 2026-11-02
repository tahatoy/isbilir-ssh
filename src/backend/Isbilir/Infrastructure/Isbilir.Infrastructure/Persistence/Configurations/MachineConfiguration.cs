using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class MachineConfiguration : IEntityTypeConfiguration<Machine>
{
    public void Configure(EntityTypeBuilder<Machine> builder)
    {
        builder.HasKey(m => m.SerialNo);
        builder.Property(m => m.SerialNo).HasMaxLength(50);
        builder.Property(m => m.ProductionBatch).HasMaxLength(30).IsRequired();
        builder.HasIndex(m => m.ProductionBatch);   // Parti bazlı arıza analizi için

        builder.HasOne(m => m.Model)
            .WithMany(mm => mm.Machines)
            .HasForeignKey(m => m.ModelId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(m => m.Customer)
            .WithMany(c => c.Machines)
            .HasForeignKey(m => m.CustomerId)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
