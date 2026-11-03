using Isbilir.Application.Common;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Machines;

public class MachineService(IApplicationDbContext db, ICurrentUser currentUser, TimeProvider clock) : IMachineService
{
    public async Task<MachineDetailDto?> GetBySerialNoAsync(string serialNo, CancellationToken ct)
    {
        // Sadece gereken kolonlar seçilir (projection); AsNoTracking: okuma sorgusu, değişiklik izleme yok.
        // VisibleTo: bayi kullanıcısı başka bayinin makinasını göremez. Kayıt "yok" gibi döner (404),
        // böylece başka bayilerin hangi seri numaralarına sahip olduğu da sızmaz.
        var row = await db.Machines.AsNoTracking()
            .VisibleTo(currentUser)
            .Where(m => m.SerialNo == serialNo)
            .Select(m => new
            {
                m.SerialNo,
                ModelCode = m.Model.Code,
                ModelName = m.Model.Name,
                m.Model.Category,
                m.Model.WarrantyMonths,
                m.CustomerId,
                CustomerTitle = m.Customer.Title,
                CustomerCity = m.Customer.City,
                m.Customer.DealerId,
                DealerName = m.Customer.Dealer.Name,
                m.SoldAt,
                m.InstalledAt,
                m.ProductionBatch,
            })
            .FirstOrDefaultAsync(ct);

        if (row is null) return null;

        // Garanti iş kuralı servis katmanında uygulanır.
        var today = DateOnly.FromDateTime(clock.GetLocalNow().DateTime);
        return new MachineDetailDto(
            row.SerialNo, row.ModelCode, row.ModelName, row.Category,
            row.CustomerId, row.CustomerTitle, row.CustomerCity, row.DealerId, row.DealerName,
            row.SoldAt, row.InstalledAt, row.ProductionBatch,
            Warranty.EndDate(row.SoldAt, row.WarrantyMonths),
            Warranty.IsActive(row.SoldAt, row.WarrantyMonths, today));
    }

    public async Task<IReadOnlyList<ServiceHistoryItemDto>?> GetServiceHistoryAsync(
        string serialNo, int take, CancellationToken ct)
    {
        if (!await db.Machines.VisibleTo(currentUser).AnyAsync(m => m.SerialNo == serialNo, ct)) return null;

        return await db.ServiceRecords.AsNoTracking()
            .Where(r => r.SerialNo == serialNo)
            .OrderByDescending(r => r.CreatedAt)
            .Take(take)
            .Select(r => new ServiceHistoryItemDto(
                r.Id,
                r.TicketId,
                r.CreatedAt,
                r.ClosedAt,
                r.ErrorCode,
                r.Symptom,
                r.Diagnosis,
                r.ActionTaken,
                r.FirstTimeFix,
                r.Technician.FullName,
                r.Parts.Select(p => new UsedPartDto(p.PartNo, p.Part.Name, p.Qty)).ToList()))
            .ToListAsync(ct);
    }
}
