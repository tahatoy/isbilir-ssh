namespace Isbilir.Application.Common.Ai;

// Python AI servisiyle konuşurken kullanılan sözleşmeler (DTO). Alan adları Python tarafındaki
// snake_case JSON ile eşleşir (AiServiceClient JSON ayarlarında snake_case kullanır).

public record AiUserContext(string UserId, string Role, int? DealerId, string? Department);

public record AiChatTurn(string Role, string Content);

public record AgentChatRequest(
    string Message,
    IReadOnlyList<AiChatTurn> History,
    AiUserContext User,
    string? SerialNo,
    int? TicketId);

public record AgentSource(string Ref, int ChunkId, string SourcePath, string Title, string SectionPath);

public record AgentToolCall(string Name, Dictionary<string, object?> Arguments, bool Ok, string Summary, int LatencyMs);

public record AgentUsage(string Model, string Provider, int InputTokens, int OutputTokens, int LatencyMs, decimal CostUsd);

public record AgentChatResponse(
    string Answer,
    IReadOnlyList<AgentSource> Citations,
    IReadOnlyList<AgentSource> Sources,
    IReadOnlyList<AgentToolCall> ToolCalls,
    IReadOnlyList<Dictionary<string, object?>> Approvals,
    AgentUsage Usage,
    int Steps,
    string StoppedReason,
    IReadOnlyList<string> Warnings,
    Dictionary<string, int>? Masked,
    string? TraceId);

public record WarrantyAiInput(
    int ClaimId,
    string SerialNo,
    string ModelCode,
    string? ErrorCode,
    string Symptom,
    string? Diagnosis,
    string? ActionTaken,
    IReadOnlyList<string> Parts,
    string ServiceDate,
    string WarrantyEnd);

public record WarrantyAiCitation(string SourcePath, string SectionPath);

public record WarrantyAiResult(
    string Suggestion,
    string Reasoning,
    IReadOnlyList<string> MisuseIndicators,
    IReadOnlyList<WarrantyAiCitation> Citations,
    AgentUsage Usage,
    IReadOnlyList<string> Warnings);

// ---------------------------------------------------------------- Faz 5
public record VoiceAiRequest(string? Transcript, string? AudioB64, string MimeType, string? SerialNo);

public record VoicePart(string? PartNo, string? Name, int Qty);

public record VoiceForm(string? SerialNo, string? ErrorCode, string? Symptom, string? Diagnosis, string? ActionTaken,
    List<VoicePart>? Parts, int? DurationMin, bool? FirstTimeFix, string? FollowUp);

public record VoiceAiResult(string Transcript, VoiceForm Form, AgentUsage Usage, string SttProvider,
    List<string> Warnings, Dictionary<string, int>? Masked);

public record AnalyticsAiResult(string Question, string? Sql, string Explanation, List<string> Columns,
    List<List<System.Text.Json.JsonElement>> Rows, int RowCount, string Answer, string? Error, int Attempts,
    AgentUsage Usage, int LatencyMs);
