namespace Isbilir.Domain.Entities;

public class AuditLog
{
    public long Id { get; set; }

    public Guid UserId { get; set; }
    public AppUser User { get; set; } = null!;

    public string Action { get; set; } = null!;    

    public string PromptHash { get; set; } = null!; 
    public string? MaskedPrompt { get; set; }

    public string? SourcesUsed { get; set; }        // JSON: kullanılan doküman bölümleri
    public string? ToolCalls { get; set; }          // JSON: çağrılan araçlar ve parametreleri

    public string Model { get; set; } = null!;      // Örn. "gemini-3.8-flash"
    public int InputTokens { get; set; }
    public int OutputTokens { get; set; }
    public decimal CostUsd { get; set; }
    public int LatencyMs { get; set; }

    public string? TraceId { get; set; }            // Langfuse trace kimliği
    public DateTime CreatedAt { get; set; }
}
