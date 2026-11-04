namespace Isbilir.Application.Common.Ai;

/// <summary>Bir LLM çağrısının (ya da agent çalıştırmasının) model, token, süre ve maliyet bilgisi.</summary>
public record LlmUsage(string Model, string Provider, int InputTokens, int OutputTokens, int LatencyMs, decimal CostUsd)
{
    public static LlmUsage None(string model = "none") => new(model, "none", 0, 0, 0, 0m);
}

/// <summary>Model fiyatları (USD / 1M token). Yerel modeller (Ollama) ücretsizdir.</summary>
public static class LlmPricing
{
    private static readonly (string Prefix, decimal Input, decimal Output)[] Prices =
    [
        ("gemini-3.5-flash-lite", 0.30m, 2.50m),
        ("gemini-3.5-flash", 1.50m, 9.00m),
    ];

    public static decimal Cost(string model, string provider, int inputTokens, int outputTokens)
    {
        if (provider == "ollama") return 0m;
        var price = Prices.Where(p => model.StartsWith(p.Prefix, StringComparison.OrdinalIgnoreCase))
            .OrderByDescending(p => p.Prefix.Length).FirstOrDefault();
        return Math.Round((inputTokens * price.Input + outputTokens * price.Output) / 1_000_000m, 8);
    }
}
