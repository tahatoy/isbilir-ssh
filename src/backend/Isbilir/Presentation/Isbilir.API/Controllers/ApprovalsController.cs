using Isbilir.Application.Features.Approvals;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Controllers;

/// <summary>İnsan onayı: agent'ın ya da kullanıcının açtığı işlem talepleri ve kararları.</summary>
[ApiController]
[Route("api/approvals")]
[Produces("application/json")]
public class ApprovalsController(IApprovalService approvals) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<ApprovalDto>>> List([FromQuery] string? status, CancellationToken ct) =>
        Ok(await approvals.ListAsync(status, ct));

    [HttpGet("{id:int}")]
    public async Task<ActionResult<ApprovalDto>> Get(int id, CancellationToken ct) => Ok(await approvals.GetAsync(id, ct));

    [HttpPost]
    public async Task<ActionResult<ApprovalDto>> Create(CreateApprovalRequest request, CancellationToken ct)
    {
        var created = await approvals.CreateAsync(request, ct);
        return CreatedAtAction(nameof(Get), new { id = created.Id }, created);
    }

    [HttpPost("{id:int}/decision")]
    public async Task<ActionResult<ApprovalDto>> Decide(int id, DecideApprovalRequest request, CancellationToken ct) =>
        Ok(await approvals.DecideAsync(id, request, ct));
}
