using Isbilir.Application.Common.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace Isbilir.Application.Features.ErrorCodes;

public class ErrorCodeService(IApplicationDbContext db) : IErrorCodeService
{
    public Task<ErrorCodeDto?> GetAsync(string modelCode, string code, CancellationToken ct) =>
        db.ErrorCodes.AsNoTracking()
            .Where(e => e.Model.Code == modelCode && e.Code == code)
            .Select(e => new ErrorCodeDto(e.Model.Code, e.Code, e.Description, e.Severity.ToString()))
            .FirstOrDefaultAsync(ct);

    public async Task<IReadOnlyList<ErrorCodeDto>> ListByModelAsync(string modelCode, CancellationToken ct) =>
        await db.ErrorCodes.AsNoTracking()
            .Where(e => e.Model.Code == modelCode)
            .OrderBy(e => e.Code)
            .Select(e => new ErrorCodeDto(e.Model.Code, e.Code, e.Description, e.Severity.ToString()))
            .ToListAsync(ct);
}
