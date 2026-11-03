using Isbilir.Domain.Entities;
using Microsoft.Data.SqlTypes;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class DocumentChunkConfiguration : IEntityTypeConfiguration<DocumentChunk>
{
    public const int EmbeddingDimensions = 768;

    public void Configure(EntityTypeBuilder<DocumentChunk> builder)
    {
        builder.HasKey(c => c.Id);

        builder.Property(c => c.SectionPath).HasMaxLength(500).IsRequired();
        builder.Property(c => c.ErrorCode).HasMaxLength(20);
        builder.Property(c => c.Content).IsRequired();   


        builder.HasIndex(c => c.ErrorCode);

        builder.HasIndex(c => new { c.DocumentId, c.ChunkIndex }).IsUnique();


        // SqlVector bir struct olduğu için boş bırakılabilmesi "?" (Nullable<T>) ile sağlanır.
        builder.Property<SqlVector<float>?>("Embedding")
            .HasColumnType($"vector({EmbeddingDimensions})");

        builder.HasOne(c => c.Document)
            .WithMany(d => d.Chunks)
            .HasForeignKey(c => c.DocumentId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}
