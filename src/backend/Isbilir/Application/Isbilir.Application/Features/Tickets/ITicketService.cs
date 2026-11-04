namespace Isbilir.Application.Features.Tickets;

public interface ITicketService
{
    Task<PagedResult<TicketListItemDto>> ListAsync(TicketQuery query, CancellationToken ct);
    Task<TicketDetailDto?> GetAsync(int id, CancellationToken ct);
    Task<TicketDetailDto> CreateAsync(CreateTicketRequest request, CancellationToken ct);

    /// <summary>Talebi LLM + iş kurallarıyla sınıflandırır ve kaydeder.</summary>
    Task<ClassificationResultDto> ClassifyAsync(int id, CancellationToken ct);

    /// <summary>Kaydetmeden sınıflandırma (değerlendirme ve arayüz önizlemesi için).</summary>
    Task<ClassificationResultDto> PreviewAsync(ClassifyPreviewRequest request, CancellationToken ct);
}
