namespace Isbilir.Application.Common;

public static class Warranty
{
    // Garanti satış tarihinden başlar, model bazında ay olarak tanımlıdır.
    public static DateOnly EndDate(DateOnly soldAt, int warrantyMonths) => soldAt.AddMonths(warrantyMonths);

    public static bool IsActive(DateOnly soldAt, int warrantyMonths, DateOnly today) =>
        today <= EndDate(soldAt, warrantyMonths);
}
