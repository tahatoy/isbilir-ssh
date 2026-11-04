namespace Isbilir.Application.Features.Approvals;

public interface IApprovalService
{
    /// <summary>Kullanıcının karar verebileceği bekleyen talepler + kendi açtığı talepler.</summary>
    Task<IReadOnlyList<ApprovalDto>> ListAsync(string? status, CancellationToken ct);
    Task<ApprovalDto> GetAsync(int id, CancellationToken ct);
    Task<ApprovalDto> CreateAsync(CreateApprovalRequest request, CancellationToken ct);
    Task<ApprovalDto> DecideAsync(int id, DecideApprovalRequest request, CancellationToken ct);
}
