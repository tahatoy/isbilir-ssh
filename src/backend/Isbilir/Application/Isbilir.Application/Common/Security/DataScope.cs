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
}
