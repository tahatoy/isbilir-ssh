using Isbilir.Application.Common.Exceptions;
using Microsoft.AspNetCore.Diagnostics;
using Microsoft.AspNetCore.Mvc;

namespace Isbilir.API.Infrastructure;

/// <summary>Servis katmanının istisnalarını standart HTTP hatalarına (RFC 9457 ProblemDetails) çevirir.</summary>
public class AppExceptionHandler(IProblemDetailsService problemDetails, ILogger<AppExceptionHandler> logger) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext context, Exception exception, CancellationToken ct)
    {
        var (status, title) = exception switch
        {
            NotFoundException => (StatusCodes.Status404NotFound, "Bulunamadı"),
            ForbiddenException => (StatusCodes.Status403Forbidden, "Yetki yok"),
            BusinessRuleException => (StatusCodes.Status422UnprocessableEntity, "İş kuralı ihlali"),
            QuotaExceededException => (StatusCodes.Status429TooManyRequests, "AI kullanım limiti"),
            ExternalServiceException => (StatusCodes.Status503ServiceUnavailable, "Dış servis kullanılamıyor"),
            _ => (0, ""),
        };
        if (status == 0) return false;   // beklenmeyen hata: varsayılan 500 işleyicisi

        if (status == StatusCodes.Status503ServiceUnavailable)
            logger.LogWarning(exception, "Dış servis hatası");

        context.Response.StatusCode = status;
        return await problemDetails.TryWriteAsync(new ProblemDetailsContext
        {
            HttpContext = context,
            Exception = exception,
            ProblemDetails = new ProblemDetails { Status = status, Title = title, Detail = exception.Message },
        });
    }
}
