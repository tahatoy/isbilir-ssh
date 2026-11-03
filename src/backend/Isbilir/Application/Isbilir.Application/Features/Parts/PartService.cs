using Isbilir.Application.Common.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.Parts;

public class PartService(IApplicationDbContext db) : IPartService
{
    public Task<PartDto?> GetByPartNoAsync(string partNo, CancellationToken ct) =>
        db.Parts.AsNoTracking()
            .Where(p => p.PartNo == partNo)
            .Select(p => new PartDto(
                p.PartNo, p.Name, p.Price, p.StockQty, p.StockQty > 0,
                p.CompatibleModels.Select(m => m.Code).ToList()))
            .FirstOrDefaultAsync(ct);

    public async Task<IReadOnlyList<PartDto>> SearchAsync(PartSearch search, CancellationToken ct)
    {
        var query = db.Parts.AsNoTracking().AsQueryable();

        if (!string.IsNullOrWhiteSpace(search.ModelCode))
            query = query.Where(p => p.CompatibleModels.Any(m => m.Code == search.ModelCode));

        if (!string.IsNullOrWhiteSpace(search.Query))
            query = query.Where(p => p.Name.Contains(search.Query) || p.PartNo.Contains(search.Query));

        if (search.InStockOnly)
            query = query.Where(p => p.StockQty > 0);

        return await query
            .OrderBy(p => p.PartNo)
            .Take(200)   // Üst sınır: yanlışlıkla tüm tablonun çekilmesini önler
            .Select(p => new PartDto(
                p.PartNo, p.Name, p.Price, p.StockQty, p.StockQty > 0,
                p.CompatibleModels.Select(m => m.Code).ToList()))
            .ToListAsync(ct);
    }
}
