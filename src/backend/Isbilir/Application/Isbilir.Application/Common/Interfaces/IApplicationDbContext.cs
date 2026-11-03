using Isbilir.Domain.Entities;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Common.Interfaces;

// Servislerin veritabanına eriştiği soyutlama. Gerçek uygulaması Infrastructure'daki IsbilirDbContext.
// Application, SQL Server'ı veya bağlantı ayarlarını bilmez; sadece bu arayüzü bilir.
public interface IApplicationDbContext
{
    DbSet<Dealer> Dealers { get; }
    DbSet<Customer> Customers { get; }
    DbSet<MachineModel> MachineModels { get; }
    DbSet<Machine> Machines { get; }
    DbSet<ErrorCode> ErrorCodes { get; }
    DbSet<Part> Parts { get; }
    DbSet<AppUser> Users { get; }
    DbSet<Ticket> Tickets { get; }
    DbSet<ServiceRecord> ServiceRecords { get; }
    DbSet<ServiceRecordPart> ServiceRecordParts { get; }
    DbSet<WarrantyClaim> WarrantyClaims { get; }
    DbSet<ApprovalRequest> ApprovalRequests { get; }
    DbSet<AuditLog> AuditLogs { get; }
    DbSet<Document> Documents { get; }
    DbSet<DocumentAllowedRole> DocumentAllowedRoles { get; }
    DbSet<DocumentChunk> DocumentChunks { get; }

    Task<int> SaveChangesAsync(CancellationToken cancellationToken = default);
}
