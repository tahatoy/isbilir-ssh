namespace Isbilir.Application.Features.WarrantyClaims;

public record WarrantyClaimListItemDto(
    int Id, string SerialNo, string ModelCode, string CustomerTitle, DateTime CreatedAt,
    string? ErrorCode, string? Diagnosis, string? AiSuggestion, string? Decision);

public record WarrantyClaimDetailDto(
    int Id,
    string SerialNo,
    string ModelCode,
    string ModelName,
    string CustomerTitle,
    DateOnly SoldAt,
    DateOnly WarrantyEndsAt,
    int ServiceRecordId,
    DateTime ServiceDate,
    string? ErrorCode,
    string Symptom,
    string? Diagnosis,
    string? ActionTaken,
    IReadOnlyList<string> Parts,
    IReadOnlyList<RuleCheck> Rules,
    string? AiSuggestion,
    string? AiReasoning,
    string? Decision,
    string? DecidedByName,
    DateTime? DecidedAt,
    DateTime CreatedAt);

public record WarrantyAssessmentDto(
    int ClaimId,
    string Suggestion,
    string Reasoning,
    string Layer,                       // "rules" (kesin kural reddetti) | "llm"
    IReadOnlyList<RuleCheck> Rules,
    IReadOnlyList<string> MisuseIndicators,
    IReadOnlyList<string> Citations,
    decimal CostUsd,
    int LatencyMs);

public record WarrantyDecisionRequest(string Decision, string? Note);
