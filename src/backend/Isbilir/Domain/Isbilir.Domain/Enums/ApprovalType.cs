namespace Isbilir.Domain.Enums;

public enum ApprovalType
{
    PartOrder = 1,         // Yedek parça siparişi
    CustomerReply = 2,     // Müşteriye giden yanıt
    WarrantyDecision = 3,  // Garanti kararı
    ServiceReport = 4      // Sesli rapordan üretilen servis formu
}
