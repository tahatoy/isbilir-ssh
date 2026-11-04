using Isbilir.Application.Common.Ai;

namespace Isbilir.Application.Common.Interfaces;

/// <summary>LLM'in talep metninden çıkardığı ham bilgi. İş kuralları (öncelik, ekip) bundan sonra kodla uygulanır.</summary>
public record TicketExtraction(
    string Category,          // Malfunction | Warranty | SparePart | Complaint | Other
    string Urgency,           // Low | Normal | High | Urgent
    string? ErrorCode,
    string? ModelCode,
    string? SerialNo,
    string? PartNo,
    string Summary);

public record ErrorCodeHint(string Code, string ModelCode, string Description);

/// <summary>Talep metninden yapılandırılmış bilgi çıkarır (structured output). Uygulaması Infrastructure'da.</summary>
public interface ITicketExtractor
{
    Task<(TicketExtraction Extraction, LlmUsage Usage)> ExtractAsync(
        string text, IReadOnlyList<ErrorCodeHint> errorCodes, CancellationToken ct);
}
