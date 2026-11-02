using Isbilir.Domain.Enums;

namespace Isbilir.Domain.Entities;

public class ErrorCode
{
    public int ModelId { get; set; }
    public MachineModel Model { get; set; } = null!;

    public string Code { get; set; } = null!;      
    public string Description { get; set; } = null!;
    public ErrorSeverity Severity { get; set; }
}
