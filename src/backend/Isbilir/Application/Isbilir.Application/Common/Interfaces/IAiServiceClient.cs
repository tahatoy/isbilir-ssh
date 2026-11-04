using Isbilir.Application.Common.Ai;

namespace Isbilir.Application.Common.Interfaces;

/// <summary>Python AI servisi (agent, garanti ön değerlendirmesi). Uygulaması Infrastructure'da (HttpClient).</summary>
public interface IAiServiceClient
{
    /// <param name="userAccessToken">Kullanıcının kendi token'ı: agent'ın araçları .NET API'sine bununla gelir.</param>
    Task<AgentChatResponse> ChatAsync(AgentChatRequest request, string userAccessToken, CancellationToken ct);

    Task<WarrantyAiResult> AssessWarrantyAsync(WarrantyAiInput input, CancellationToken ct);

    Task<VoiceAiResult> VoiceReportAsync(VoiceAiRequest request, CancellationToken ct);

    Task<AnalyticsAiResult> AnalyticsAskAsync(string question, CancellationToken ct);

    /// <summary>Trend uyarıları ve arıza kümeleri (AI servisinin JSON'u olduğu gibi).</summary>
    Task<System.Text.Json.JsonElement> GetAsync(string path, CancellationToken ct);
}
