namespace Isbilir.Domain.Enums;

public enum TicketStatus
{
    New = 1,          // Geldi, henüz sınıflandırılmadı
    Classified = 2,   // AI sınıflandırdı
    Assigned = 3,
    InProgress = 4,
    Resolved = 5,
    Closed = 6
}
