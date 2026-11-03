using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class DocumentAllowedRoleConfiguration : IEntityTypeConfiguration<DocumentAllowedRole>
{
    public void Configure(EntityTypeBuilder<DocumentAllowedRole> builder)
    {
        builder.HasKey(r => new { r.DocumentId, r.Role });
        builder.Property(r => r.Role).HasConversion<string>().HasMaxLength(30);


        builder.HasIndex(r => r.Role);

        builder.HasOne(r => r.Document)
            .WithMany(d => d.AllowedRoles)
            .HasForeignKey(r => r.DocumentId)
            .OnDelete(DeleteBehavior.Cascade);  
    }
}
