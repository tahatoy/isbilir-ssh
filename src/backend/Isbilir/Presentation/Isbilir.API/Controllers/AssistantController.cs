using Isbilir.Application.Features.Assistant;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>Teşhis asistanı (agent). Yanıt kaynaklı ve audit log'a yazılır.</summary>
[ApiController]
[Route("api/assistant")]
[Produces("application/json")]
public class AssistantController(IAssistantService assistant) : ControllerBase
{
    [HttpPost("chat")]
    public async Task<ActionResult<AssistantReplyDto>> Chat(AssistantChatRequest request, CancellationToken ct) =>
        Ok(await assistant.ChatAsync(request, ct));
}
