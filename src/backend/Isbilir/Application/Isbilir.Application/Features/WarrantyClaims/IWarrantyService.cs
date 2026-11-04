namespace Isbilir.Application.Features.WarrantyClaims;

public interface IWarrantyService
{
    Task<IReadOnlyList<WarrantyClaimListItemDto>> ListAsync(bool pendingOnly, int take, CancellationToken ct);
    Task<WarrantyClaimDetailDto> GetAsync(int id, CancellationToken ct);

    /// <summary>İki katmanlı ön değerlendirme. save=false: öneri kaydedilmez (değerlendirme setleri için).</summary>
    Task<WarrantyAssessmentDto> AssessAsync(int id, bool save, CancellationToken ct);

    /// <summary>Garanti uzmanının nihai kararı.</summary>
    Task<WarrantyClaimDetailDto> DecideAsync(int id, WarrantyDecisionRequest request, CancellationToken ct);
}
