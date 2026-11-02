using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class AuditLogConfiguration : IEntityTypeConfiguration<AuditLog>
{
    public void Configure(EntityTypeBuilder<AuditLog> builder)
    {
        builder.HasKey(a => a.Id);
        builder.Property(a => a.Action).HasMaxLength(50).IsRequired();
        builder.Property(a => a.PromptHash).HasMaxLength(64).IsFixedLength().IsRequired();   
        builder.Property(a => a.MaskedPrompt).HasMaxLength(4000);
        builder.Property(a => a.SourcesUsed).HasColumnType("json");
        builder.Property(a => a.ToolCalls).HasColumnType("json");
        builder.Property(a => a.Model).HasMaxLength(50).IsRequired();
        builder.Property(a => a.CostUsd).HasPrecision(18, 8);   
        builder.Property(a => a.TraceId).HasMaxLength(100);

        builder.HasIndex(a => a.CreatedAt);
        builder.HasIndex(a => new { a.UserId, a.CreatedAt });

        builder.HasOne(a => a.User)
            .WithMany()
            .HasForeignKey(a => a.UserId)
            .OnDelete(DeleteBehavior.Restrict);  
    }
}
