using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class DocumentConfiguration : IEntityTypeConfiguration<Document>
{
    public void Configure(EntityTypeBuilder<Document> builder)
    {
        builder.HasKey(d => d.Id);

        builder.Property(d => d.SourcePath).HasMaxLength(300).IsRequired();
        builder.HasIndex(d => d.SourcePath).IsUnique();   

        builder.Property(d => d.Title).HasMaxLength(300).IsRequired();
        builder.Property(d => d.DocType).HasMaxLength(30).IsRequired();
        builder.Property(d => d.ModelCode).HasMaxLength(20);
        builder.Property(d => d.Version).HasMaxLength(20).IsRequired();
        builder.Property(d => d.ContentHash).HasMaxLength(64).IsFixedLength().IsRequired();  
    }
}
