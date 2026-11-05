namespace Isbilir.Application.Common.Exceptions;

// Servisler iş kuralı ihlallerini bu istisnalarla bildirir; API katmanı bunları standart HTTP hatalarına
// (ProblemDetails) çevirir. Böylece servisler HTTP'yi bilmez.
public class NotFoundException(string message) : Exception(message);

public class ForbiddenException(string message) : Exception(message);

/// <summary>İstek geçerli ama iş kuralına aykırı (ör. stok yetersiz, kendi talebini onaylama).</summary>
public class BusinessRuleException(string message) : Exception(message);

/// <summary>Dış servis (LLM, AI servisi) kullanılamıyor.</summary>
public class ExternalServiceException(string message, Exception? inner = null) : Exception(message, inner);

/// <summary>AI kullanım limiti (günlük bütçe ya da istek sıklığı) aşıldı. HTTP 429.</summary>
public class QuotaExceededException(string message) : Exception(message);
