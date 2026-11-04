using System.Text.Json;

namespace Isbilir.Application.Features.Approvals;

public record CreateApprovalRequest(string Type, string Summary, JsonElement Payload, string? RequestedVia);

public record ApprovalDto(
    int Id,
    string Type,
    string Summary,
    JsonElement Payload,
    string Status,
    Guid RequestedById,
    string RequestedByName,
    string RequestedVia,
    Guid? DecidedById,
    string? DecidedByName,
    string? DecisionNote,
    DateTime CreatedAt,
    DateTime? DecidedAt,
    bool CanDecide);

public record DecideApprovalRequest(bool Approve, string? Note);

public record PartOrderPayload(string SerialNo, IReadOnlyList<PartOrderItem> Items, string? Reason);

public record PartOrderItem(string PartNo, int Qty);

public record CustomerReplyPayload(int? TicketId, string? SerialNo, string Message);
