namespace Isbilir.Application.Features.Tickets;

public record TicketListItemDto(
    int Id,
    DateTime CreatedAt,
    string Channel,
    int CustomerId,
    string CustomerTitle,
    string? SerialNo,
    string? Category,
    string? Priority,
    string Status,
    string? AssignedTeam,
    string Preview);

public record TicketDetailDto(
    int Id,
    DateTime CreatedAt,
    string Channel,
    int CustomerId,
    string CustomerTitle,
    string CustomerCity,
    string DealerName,
    string? SerialNo,
    string? ModelCode,
    string RawText,
    string? Category,
    string? Priority,
    string Status,
    string? AssignedTeam,
    IReadOnlyList<TicketServiceRecordDto> ServiceRecords);

public record TicketServiceRecordDto(int Id, DateTime CreatedAt, DateTime? ClosedAt, string? ErrorCode, string? Diagnosis);

public record TicketQuery(string? Status, string? Category, bool UnclassifiedOnly = false, int Page = 1, int PageSize = 25);

public record PagedResult<T>(IReadOnlyList<T> Items, int Total, int Page, int PageSize);

public record CreateTicketRequest(int CustomerId, string Channel, string RawText, string? SerialNo, bool Classify = true);

public record ClassifyPreviewRequest(string RawText, int? CustomerId);

/// <summary>Sınıflandırma sonucu: LLM'in çıkardığı ham bilgi + kodla uygulanan kurallar + doğrulama notları.</summary>
public record ClassificationResultDto(
    string Category,
    string Priority,
    string AssignedTeam,
    string? SerialNo,
    string? ModelCode,
    string? ErrorCode,
    string? PartNo,
    string Summary,
    string PrioritySource,          // "error_code_severity" | "category_rule" | "llm_urgency"
    string? SerialSource,           // "text" | "customer_fleet" | null
    IReadOnlyList<string> Notes,
    string Model,
    int InputTokens,
    int OutputTokens,
    decimal CostUsd,
    int LatencyMs);
