using Isbilir.API.Infrastructure;
using Microsoft.AspNetCore.RateLimiting;
using Isbilir.Application.Features.Tickets;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

[ApiController]
[Route("api/tickets")]
[Produces("application/json")]
public class TicketsController(ITicketService tickets) : ControllerBase
{
    /// <summary>Talep listesi (bayi kullanıcısı yalnızca kendi müşterilerininkini görür).</summary>
    [HttpGet]
    public async Task<ActionResult<PagedResult<TicketListItemDto>>> List([FromQuery] TicketQuery query, CancellationToken ct) =>
        Ok(await tickets.ListAsync(query, ct));

    [HttpGet("{id:int}")]
    public async Task<ActionResult<TicketDetailDto>> Get(int id, CancellationToken ct)
    {
        var ticket = await tickets.GetAsync(id, ct);
        return ticket is null ? NotFound() : Ok(ticket);
    }

    /// <summary>Yeni talep; varsayılan olarak hemen sınıflandırılır.</summary>
    [HttpPost]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<TicketDetailDto>> Create(CreateTicketRequest request, CancellationToken ct)
    {
        var ticket = await tickets.CreateAsync(request, ct);
        return CreatedAtAction(nameof(Get), new { id = ticket.Id }, ticket);
    }

    /// <summary>LLM (structured output) + iş kurallarıyla sınıflandır ve kaydet.</summary>
    [HttpPost("{id:int}/classify")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<ClassificationResultDto>> Classify(int id, CancellationToken ct) =>
        Ok(await tickets.ClassifyAsync(id, ct));

    /// <summary>Kaydetmeden sınıflandırma önizlemesi (değerlendirme seti bu uç noktayı kullanır).</summary>
    [HttpPost("classify-preview")]
    [AiBudget, EnableRateLimiting(AiLimits.RatePolicy)]
    public async Task<ActionResult<ClassificationResultDto>> Preview(ClassifyPreviewRequest request, CancellationToken ct) =>
        Ok(await tickets.PreviewAsync(request, ct));
}
