using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class ErrorCodeConfiguration : IEntityTypeConfiguration<ErrorCode>
{
    public void Configure(EntityTypeBuilder<ErrorCode> builder)
    {
        // Bileşik anahtar: aynı kod farklı modellerde farklı anlama gelebilir.
        builder.HasKey(e => new { e.ModelId, e.Code });
        builder.Property(e => e.Code).HasMaxLength(20);
        builder.Property(e => e.Description).HasMaxLength(500).IsRequired();

        // Enum veritabanında sayı yerine okunabilir metin olarak saklanır ("High" gibi).
        builder.Property(e => e.Severity).HasConversion<string>().HasMaxLength(20);

        builder.HasOne(e => e.Model)
            .WithMany(m => m.ErrorCodes)
            .HasForeignKey(e => e.ModelId)
            .OnDelete(DeleteBehavior.Cascade);   // Model silinirse hata kodları da gider
    }
}
