using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class WarrantyClaimConfiguration : IEntityTypeConfiguration<WarrantyClaim>
{
    public void Configure(EntityTypeBuilder<WarrantyClaim> builder)
    {
        builder.HasKey(w => w.Id);
        builder.Property(w => w.SerialNo).HasMaxLength(50).IsRequired();
        builder.Property(w => w.AiSuggestion).HasConversion<string>().HasMaxLength(20);
        builder.Property(w => w.AiReasoning);                 
        builder.Property(w => w.Decision).HasConversion<string>().HasMaxLength(20);

        builder.HasIndex(w => w.Decision);

        builder.HasOne(w => w.Machine)
            .WithMany(m => m.WarrantyClaims)
            .HasForeignKey(w => w.SerialNo)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(w => w.ServiceRecord)
            .WithMany(r => r.WarrantyClaims)
            .HasForeignKey(w => w.ServiceRecordId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(w => w.DecidedBy)
            .WithMany()
            .HasForeignKey(w => w.DecidedById)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
