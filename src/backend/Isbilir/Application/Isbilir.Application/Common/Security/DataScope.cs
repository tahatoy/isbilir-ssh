using Isbilir.Application.Common.Interfaces;
using Isbilir.Domain.Entities;

namespace Isbilir.Application.Common.Security;

// Satır bazlı yetki: kullanıcının görebileceği kayıtları sorgu seviyesinde filtreler.
// Filtre SQL'e çevrilir; yetkisiz kayıt veritabanından hiç gelmez.
public static class DataScope
{
    public static IQueryable<Machine> VisibleTo(this IQueryable<Machine> query, ICurrentUser user)
    {
        if (!user.IsDealerUser) return query;

        // Bayi kullanıcısının bayisi bilinmiyorsa hiçbir kayıt görmez (güvenli varsayılan).
        var dealerId = user.DealerId ?? -1;
        return query.Where(m => m.Customer.DealerId == dealerId);
    }

    public static IQueryable<Ticket> VisibleTo(this IQueryable<Ticket> query, ICurrentUser user)
    {
        if (!user.IsDealerUser) return query;
        var dealerId = user.DealerId ?? -1;
        return query.Where(t => t.Customer.DealerId == dealerId);
    }

    public static IQueryable<WarrantyClaim> VisibleTo(this IQueryable<WarrantyClaim> query, ICurrentUser user)
    {
        if (!user.IsDealerUser) return query;
        var dealerId = user.DealerId ?? -1;
        return query.Where(w => w.Machine.Customer.DealerId == dealerId);
    }
}
