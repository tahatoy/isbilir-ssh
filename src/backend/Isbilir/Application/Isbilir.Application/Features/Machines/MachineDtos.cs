namespace Isbilir.Application.Features.Machines;

// Müşterinin iletişim bilgileri (telefon, e-posta) bilinçli olarak yok: veri minimizasyonu.
public record MachineDetailDto(
    string SerialNo,
    string ModelCode,
    string ModelName,
    string Category,
    int CustomerId,
    string CustomerTitle,
    string CustomerCity,
    int DealerId,
    string DealerName,
    DateOnly SoldAt,
    DateOnly? InstalledAt,
    string ProductionBatch,
    DateOnly WarrantyEndsAt,
    bool IsUnderWarranty);

public record UsedPartDto(string PartNo, string Name, int Qty);

public record ServiceHistoryItemDto(
    int Id,
    int TicketId,
    DateTime CreatedAt,
    DateTime? ClosedAt,
    string? ErrorCode,
    string Symptom,
    string? Diagnosis,
    string? ActionTaken,
    bool? FirstTimeFix,
    string TechnicianName,
    IReadOnlyList<UsedPartDto> Parts);
