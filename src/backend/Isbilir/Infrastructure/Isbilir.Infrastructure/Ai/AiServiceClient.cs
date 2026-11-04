using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Isbilir.Application.Common.Ai;
using Isbilir.Application.Common.Exceptions;
using Isbilir.Application.Common.Interfaces;

namespace Isbilir.Infrastructure.Ai;

/// <summary>Python AI servisine typed HttpClient. Python tarafı snake_case JSON kullanır.</summary>
public class AiServiceClient(HttpClient http, AiServiceOptions options) : IAiServiceClient
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web)
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower,
    };

    public Task<AgentChatResponse> ChatAsync(AgentChatRequest request, string userAccessToken, CancellationToken ct) =>
        PostAsync<AgentChatResponse>("/agent/chat", request, userAccessToken, ct);

    public Task<WarrantyAiResult> AssessWarrantyAsync(WarrantyAiInput input, CancellationToken ct) =>
        PostAsync<WarrantyAiResult>("/warranty/assess", input, null, ct);

    public Task<VoiceAiResult> VoiceReportAsync(VoiceAiRequest request, CancellationToken ct) =>
        PostAsync<VoiceAiResult>("/voice/report", request, null, ct);

    public Task<AnalyticsAiResult> AnalyticsAskAsync(string question, CancellationToken ct) =>
        PostAsync<AnalyticsAiResult>("/analytics/ask", new { question }, null, ct);

    public Task<JsonElement> GetAsync(string path, CancellationToken ct) => SendAsync<JsonElement>(HttpMethod.Get, path, null, null, ct);

    private Task<T> PostAsync<T>(string path, object body, string? userToken, CancellationToken ct) =>
        SendAsync<T>(HttpMethod.Post, path, body, userToken, ct);

    private async Task<T> SendAsync<T>(HttpMethod method, string path, object? body, string? userToken, CancellationToken ct)
    {
        using var message = new HttpRequestMessage(method, options.BaseUrl + path)
        {
            Content = body is null ? null : JsonContent.Create(body, body.GetType(), options: Json),
        };
        if (!string.IsNullOrEmpty(options.InternalKey)) message.Headers.Add("X-Internal-Key", options.InternalKey);
        if (userToken is not null) message.Headers.Add("X-User-Token", userToken);

        HttpResponseMessage response;
        try
        {
            response = await http.SendAsync(message, ct);
        }
        catch (HttpRequestException ex)
        {
            throw new ExternalServiceException($"AI servisine ulaşılamadı ({options.BaseUrl}). Servis çalışıyor mu?", ex);
        }
        catch (TaskCanceledException ex) when (!ct.IsCancellationRequested)
        {
            throw new ExternalServiceException("AI servisi zaman aşımına uğradı.", ex);
        }

        using (response)
        {
            if (!response.IsSuccessStatusCode)
            {
                var detail = await response.Content.ReadAsStringAsync(ct);
                throw response.StatusCode == HttpStatusCode.Unauthorized
                    ? new ExternalServiceException("AI servisi iç anahtarı reddetti (AI_SERVICE_INTERNAL_KEY).")
                    : new ExternalServiceException($"AI servisi hata döndürdü ({(int)response.StatusCode}): {Truncate(detail)}");
            }
            return await response.Content.ReadFromJsonAsync<T>(Json, ct)
                   ?? throw new ExternalServiceException("AI servisi boş yanıt döndürdü.");
        }
    }

    private static string Truncate(string s) => s.Length > 300 ? s[..300] : s;
}
