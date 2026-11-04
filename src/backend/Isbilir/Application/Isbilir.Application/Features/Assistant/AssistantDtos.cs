using Isbilir.Application.Common.Ai;

namespace Isbilir.Application.Features.Assistant;

public record AssistantChatRequest(string Message, IReadOnlyList<AiChatTurn>? History, string? SerialNo, int? TicketId);

public record AssistantReplyDto(
    string Answer,
    IReadOnlyList<AgentSource> Citations,
    IReadOnlyList<AgentToolCall> ToolCalls,
    IReadOnlyList<Dictionary<string, object?>> Approvals,
    IReadOnlyList<string> Warnings,
    string Model,
    string Provider,
    int InputTokens,
    int OutputTokens,
    decimal CostUsd,
    int LatencyMs,
    int Steps,
    IReadOnlyDictionary<string, int> Masked,
    string? TraceId);
