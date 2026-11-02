using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class PartConfiguration : IEntityTypeConfiguration<Part>
{
    public void Configure(EntityTypeBuilder<Part> builder)
    {
        builder.HasKey(p => p.PartNo);
        builder.Property(p => p.PartNo).HasMaxLength(30);
        builder.Property(p => p.Name).HasMaxLength(200).IsRequired();
        builder.Property(p => p.Price).HasPrecision(18, 2);

        // Çoka çok: EF ara tabloyu kendisi oluşturur, adını biz veriyoruz.
        builder.HasMany(p => p.CompatibleModels)
            .WithMany(m => m.CompatibleParts)
            .UsingEntity(j => j.ToTable("PartCompatibility"));
    }
}
