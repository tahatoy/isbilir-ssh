using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Isbilir.Infrastructure.Persistence.Configurations;

public class CustomerConfiguration : IEntityTypeConfiguration<Customer>
{
    public void Configure(EntityTypeBuilder<Customer> builder)
    {
        builder.HasKey(c => c.Id);
        builder.Property(c => c.Title).HasMaxLength(250).IsRequired();
        builder.Property(c => c.TaxNo).HasMaxLength(11).IsRequired();   
        builder.HasIndex(c => c.TaxNo).IsUnique();
        builder.Property(c => c.City).HasMaxLength(50).IsRequired();
        builder.Property(c => c.PhoneNumber).HasMaxLength(20);
        builder.Property(c => c.Email).HasMaxLength(254);

        builder.HasOne(c => c.Dealer)
            .WithMany(d => d.Customers)
            .HasForeignKey(c => c.DealerId)
            .OnDelete(DeleteBehavior.Restrict);   
    }
}
