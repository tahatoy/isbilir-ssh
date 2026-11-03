using Isbilir.Application.Features.ErrorCodes;
using Isbilir.Application.Features.Machines;
using Isbilir.Application.Features.Parts;
using Isbilir.Application.Features.Users;
using Microsoft.Extensions.DependencyInjection;

namespace Isbilir.Application;

public static class DependencyInjection
{
    public static IServiceCollection AddApplication(this IServiceCollection services)
    {
        services.AddScoped<IMachineService, MachineService>();
        services.AddScoped<IPartService, PartService>();
        services.AddScoped<IErrorCodeService, ErrorCodeService>();
        services.AddScoped<IUserService, UserService>();
        return services;
    }
}
