using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class ServiceRecordPartConfiguration : IEntityTypeConfiguration<ServiceRecordPart>
{
    public void Configure(EntityTypeBuilder<ServiceRecordPart> builder)
    {
        builder.HasKey(p => new { p.ServiceRecordId, p.PartNo });
        builder.Property(p => p.PartNo).HasMaxLength(30);
        builder.ToTable(t => t.HasCheckConstraint("CK_ServiceRecordParts_Qty", "[Qty] > 0"));

        builder.HasOne(p => p.ServiceRecord)
            .WithMany(r => r.Parts)
            .HasForeignKey(p => p.ServiceRecordId)
            .OnDelete(DeleteBehavior.Cascade);

        builder.HasOne(p => p.Part)
            .WithMany()
            .HasForeignKey(p => p.PartNo)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
