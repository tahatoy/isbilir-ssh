using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class ApprovalRequestConfiguration : IEntityTypeConfiguration<ApprovalRequest>
{
    public void Configure(EntityTypeBuilder<ApprovalRequest> builder)
    {
        builder.HasKey(a => a.Id);
        builder.Property(a => a.Type).HasConversion<string>().HasMaxLength(30);
        builder.Property(a => a.Status).HasConversion<string>().HasMaxLength(20);
        builder.Property(a => a.RequestedVia).HasConversion<string>().HasMaxLength(20);


        builder.Property(a => a.Summary).HasMaxLength(300).IsRequired();
        builder.Property(a => a.Payload).HasColumnType("json").IsRequired();
        builder.Property(a => a.DecisionNote).HasMaxLength(1000);

        builder.HasIndex(a => new { a.Status, a.Type, a.CreatedAt });

        builder.HasOne(a => a.RequestedBy)
            .WithMany()
            .HasForeignKey(a => a.RequestedById)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(a => a.DecidedBy)
            .WithMany()
            .HasForeignKey(a => a.DecidedById)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
