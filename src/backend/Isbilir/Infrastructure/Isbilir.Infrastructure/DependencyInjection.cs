using Isbilir.Application.Common.Interfaces;
using Isbilir.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Isbilir.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, string connectionString)
    {
        services.AddDbContext<IsbilirDbContext>(options => options.UseSqlServer(connectionString));
        // Servisler IApplicationDbContext ister; karşılığında aynı (scoped) IsbilirDbContext verilir.
        services.AddScoped<IApplicationDbContext>(sp => sp.GetRequiredService<IsbilirDbContext>());

        // Saat soyutlaması: testlerde sabit bir tarih verebilmek için doğrudan DateTime.Now kullanılmaz.
        services.AddSingleton(TimeProvider.System);
        return services;
    }
}
