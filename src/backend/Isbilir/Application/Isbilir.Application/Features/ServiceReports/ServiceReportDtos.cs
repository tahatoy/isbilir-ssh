using Isbilir.Application.Common.Ai;

namespace Isbilir.Application.Features.ServiceReports;

public record ServiceReportDraftDto(
    int TicketId,
    string? SerialNo,
    string Transcript,
    VoiceForm Form,
    IReadOnlyList<ResolvedPartDto> Parts,
    IReadOnlyList<string> Notes,
    string SttProvider,
    decimal CostUsd,
    int LatencyMs);

public record ResolvedPartDto(string? PartNo, string? Name, int Qty, bool Compatible, string? Note);

public record SubmitServiceReportRequest(
    int TicketId,
    string SerialNo,
    string? ErrorCode,
    string Symptom,
    string Diagnosis,
    string ActionTaken,
    IReadOnlyList<SubmitPart>? Parts,
    int? DurationMin,
    bool? FirstTimeFix);

public record SubmitPart(string PartNo, int Qty);
