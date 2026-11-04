using Isbilir.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore.Infrastructure;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace Isbilir.Infrastructure.Migrations
{
    /// <summary>
    /// Faz 5: Yönetici analizi (text-to-SQL) için salt okunur view'lar ve yalnızca bu view'ları okuyabilen,
    /// girişi olmayan bir veritabanı kullanıcısı. LLM'in ürettiği SQL bu kullanıcı adına (EXECUTE AS USER)
    /// çalıştırılır: doğrulayıcı bir şeyi kaçırsa bile tablolara yazamaz, kişisel veriye (müşteri adı, telefon,
    /// kullanıcılar) erişemez. View'larda kişisel veri yoktur (veri minimizasyonu).
    /// </summary>
    [DbContext(typeof(IsbilirDbContext))]
    [Migration("20261104130000_AddAnalyticsViews")]
    public partial class AddAnalyticsViews : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                CREATE OR ALTER VIEW dbo.vw_ServiceRecords AS
                SELECT sr.Id AS ServiceRecordId, sr.TicketId, sr.CreatedAt AS ServiceDate, sr.ClosedAt,
                       m.SerialNo, mm.Code AS ModelCode, mm.Name AS ModelName, m.ProductionBatch, m.SoldAt,
                       sr.ErrorCode, sr.Symptom, sr.Diagnosis, sr.ActionTaken, sr.DurationMin, sr.FirstTimeFix,
                       c.City AS CustomerCity, d.Name AS DealerName, d.Region
                FROM dbo.ServiceRecords sr
                JOIN dbo.Machines m ON m.SerialNo = sr.SerialNo
                JOIN dbo.MachineModels mm ON mm.Id = m.ModelId
                JOIN dbo.Customers c ON c.Id = m.CustomerId
                JOIN dbo.Dealers d ON d.Id = c.DealerId
                """);
            migrationBuilder.Sql("""
                CREATE OR ALTER VIEW dbo.vw_ServiceRecordParts AS
                SELECT srp.ServiceRecordId, srp.PartNo, p.Name AS PartName, srp.Qty, p.Price AS UnitPrice
                FROM dbo.ServiceRecordParts srp JOIN dbo.Parts p ON p.PartNo = srp.PartNo
                """);
            migrationBuilder.Sql("""
                CREATE OR ALTER VIEW dbo.vw_WarrantyClaims AS
                SELECT w.Id AS ClaimId, w.ServiceRecordId, w.SerialNo, mm.Code AS ModelCode, m.ProductionBatch,
                       w.CreatedAt, w.Decision, w.AiSuggestion, w.DecidedAt, sr.ErrorCode, sr.Diagnosis, d.Region
                FROM dbo.WarrantyClaims w
                JOIN dbo.Machines m ON m.SerialNo = w.SerialNo
                JOIN dbo.MachineModels mm ON mm.Id = m.ModelId
                JOIN dbo.ServiceRecords sr ON sr.Id = w.ServiceRecordId
                JOIN dbo.Customers c ON c.Id = m.CustomerId
                JOIN dbo.Dealers d ON d.Id = c.DealerId
                """);
            migrationBuilder.Sql("""
                CREATE OR ALTER VIEW dbo.vw_Tickets AS
                SELECT t.Id AS TicketId, t.CreatedAt, t.Channel, t.Category, t.Priority, t.Status, t.AssignedTeam,
                       t.SerialNo, mm.Code AS ModelCode, d.Region
                FROM dbo.Tickets t
                JOIN dbo.Customers c ON c.Id = t.CustomerId
                JOIN dbo.Dealers d ON d.Id = c.DealerId
                LEFT JOIN dbo.Machines m ON m.SerialNo = t.SerialNo
                LEFT JOIN dbo.MachineModels mm ON mm.Id = m.ModelId
                """);
            migrationBuilder.Sql("""
                CREATE OR ALTER VIEW dbo.vw_Machines AS
                SELECT m.SerialNo, mm.Code AS ModelCode, mm.Name AS ModelName, m.ProductionBatch, m.SoldAt,
                       m.InstalledAt, mm.WarrantyMonths, c.City AS CustomerCity, d.Name AS DealerName, d.Region
                FROM dbo.Machines m
                JOIN dbo.MachineModels mm ON mm.Id = m.ModelId
                JOIN dbo.Customers c ON c.Id = m.CustomerId
                JOIN dbo.Dealers d ON d.Id = c.DealerId
                """);
            migrationBuilder.Sql("""
                IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'isbilir_analytics')
                    CREATE USER isbilir_analytics WITHOUT LOGIN;
                GRANT SELECT ON dbo.vw_ServiceRecords TO isbilir_analytics;
                GRANT SELECT ON dbo.vw_ServiceRecordParts TO isbilir_analytics;
                GRANT SELECT ON dbo.vw_WarrantyClaims TO isbilir_analytics;
                GRANT SELECT ON dbo.vw_Tickets TO isbilir_analytics;
                GRANT SELECT ON dbo.vw_Machines TO isbilir_analytics;
                """);
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                IF EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'isbilir_analytics') DROP USER isbilir_analytics;
                DROP VIEW IF EXISTS dbo.vw_Machines;
                DROP VIEW IF EXISTS dbo.vw_Tickets;
                DROP VIEW IF EXISTS dbo.vw_WarrantyClaims;
                DROP VIEW IF EXISTS dbo.vw_ServiceRecordParts;
                DROP VIEW IF EXISTS dbo.vw_ServiceRecords;
                """);
        }
    }
}
