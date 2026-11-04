using Isbilir.Domain.Entities;
using Microsoft.Data.SqlTypes;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class ServiceRecordConfiguration : IEntityTypeConfiguration<ServiceRecord>
{
    public void Configure(EntityTypeBuilder<ServiceRecord> builder)
    {
        builder.HasKey(r => r.Id);
        builder.Property(r => r.SerialNo).HasMaxLength(50).IsRequired();
        builder.Property(r => r.Symptom).HasMaxLength(2000).IsRequired();
        builder.Property(r => r.ErrorCode).HasMaxLength(20);   
        builder.Property(r => r.Diagnosis).HasMaxLength(2000);
        builder.Property(r => r.ActionTaken).HasMaxLength(2000);

        builder.HasIndex(r => r.ClosedAt);

        // Benzer arıza araması için vektör (shadow property). Python servisi kapanmış kayıtların
        // belirti + teşhis + işlem metnini embed edip bu kolona yazar.
        builder.Property<SqlVector<float>?>("CaseEmbedding")
            .HasColumnType($"vector({DocumentChunkConfiguration.EmbeddingDimensions})");

        builder.HasOne(r => r.Ticket)
            .WithMany(t => t.ServiceRecords)
            .HasForeignKey(r => r.TicketId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(r => r.Machine)
            .WithMany(m => m.ServiceRecords)
            .HasForeignKey(r => r.SerialNo)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(r => r.Technician)
            .WithMany(u => u.ServiceRecords)
            .HasForeignKey(r => r.TechnicianId)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
