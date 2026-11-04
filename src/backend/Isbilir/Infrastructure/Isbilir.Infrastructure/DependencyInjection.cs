using System.ClientModel;
using Isbilir.Application.Common.Interfaces;
using Isbilir.Infrastructure.Ai;
using Isbilir.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.AI;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using OpenAI;

namespace Isbilir.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, string connectionString,
        IConfiguration configuration)
    {
        services.AddDbContext<IsbilirDbContext>(options => options.UseSqlServer(connectionString));
        // Servisler IApplicationDbContext ister; karşılığında aynı (scoped) IsbilirDbContext verilir.
        services.AddScoped<IApplicationDbContext>(sp => sp.GetRequiredService<IsbilirDbContext>());

        // Saat soyutlaması: testlerde sabit bir tarih verebilmek için doğrudan DateTime.Now kullanılmaz.
        services.AddSingleton(TimeProvider.System);

        // LLM (talep sınıflandırma): Microsoft.Extensions.AI IChatClient, OpenAI uyumlu uç nokta (Gemini ya da Ollama)
        var llm = LlmOptions.From(configuration);
        services.AddSingleton(llm);
        services.AddSingleton<IChatClient>(_ =>
            new OpenAIClient(new ApiKeyCredential(string.IsNullOrWhiteSpace(llm.ApiKey) ? "missing" : llm.ApiKey),
                    new OpenAIClientOptions { Endpoint = new Uri(llm.Endpoint), NetworkTimeout = TimeSpan.FromSeconds(60) })
                .GetChatClient(llm.Model)
                .AsIChatClient());
        services.AddScoped<ITicketExtractor, LlmTicketExtractor>();

        // Python AI servisi (agent, garanti ön değerlendirmesi)
        services.AddSingleton(AiServiceOptions.From(configuration));
        services.AddHttpClient<IAiServiceClient, AiServiceClient>(client => client.Timeout = TimeSpan.FromSeconds(150));
        return services;
    }
}
