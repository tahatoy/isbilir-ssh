using Microsoft.Extensions.Configuration;

namespace Isbilir.Infrastructure.Ai;

/// <summary>
/// LLM sağlayıcı ayarları. Değerler repo kökündeki .env'den gelir (Python servisiyle aynı anahtarlar):
///   LLM_PROVIDER=gemini | ollama, GEMINI_API_KEY, GEMINI_MODEL, OLLAMA_URL, OLLAMA_MODEL
/// İki sağlayıcı da OpenAI uyumlu API sunduğu için tek bir istemci (Microsoft.Extensions.AI + OpenAI) yeterli.
/// </summary>
public sealed record LlmOptions(string Provider, string Model, string Endpoint, string? ApiKey, bool UseJsonSchema)
{
    public const string GeminiOpenAiEndpoint = "https://generativelanguage.googleapis.com/v1beta/openai/";

    public static LlmOptions From(IConfiguration config)
    {
        var provider = (config["LLM_PROVIDER"] ?? "gemini").Trim().ToLowerInvariant();
        return provider == "ollama"
            ? new LlmOptions("ollama", config["OLLAMA_MODEL"] ?? "qwen3:8b",
                (config["OLLAMA_URL"] ?? "http://localhost:11434").TrimEnd('/') + "/v1/", "ollama", UseJsonSchema: true)
            : new LlmOptions("gemini", config["GEMINI_MODEL"] ?? "gemini-3.5-flash-lite",
                GeminiOpenAiEndpoint, config["GEMINI_API_KEY"], UseJsonSchema: true);
    }
}

public sealed record AiServiceOptions(string BaseUrl, string? InternalKey)
{
    public static AiServiceOptions From(IConfiguration config) =>
        new((config["AI_SERVICE_URL"] ?? "http://localhost:8000").TrimEnd('/'), config["AI_SERVICE_INTERNAL_KEY"]);
}
