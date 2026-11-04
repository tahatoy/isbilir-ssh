namespace Isbilir.Application.Features.Assistant;

public interface IAssistantService
{
    Task<AssistantReplyDto> ChatAsync(AssistantChatRequest request, CancellationToken ct);
}
