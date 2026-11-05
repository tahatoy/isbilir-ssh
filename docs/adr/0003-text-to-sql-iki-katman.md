# ADR-0003: Text-to-SQL için iki katmanlı koruma

**Durum:** Kabul edildi (Kasım 2026)

**Bağlam:** Yönetici doğal dilde soru soruyor, LLM SQL üretiyor. Üretilen SQL'e güvenmek mümkün değil.

**Karar:** (1) sqlglot ile ayrıştırıp yalnızca tek SELECT, yalnızca 5 view, satır limiti; (2) sorgu login'i olmayan
`isbilir_analytics` kullanıcısıyla (`EXECUTE AS USER`) çalışır, bu kullanıcının yalnızca view'larda SELECT yetkisi
var. View'larda kişisel veri yok.

**Sonuç:** Doğrulayıcı bir şeyi kaçırsa bile veritabanı reddeder. 10/10 saldırı engellendi, 6/6 soru doğru.
Bedeli: view'larda olmayan bir soru yanıtlanamaz; yeni ihtiyaç view'a eklenerek açılır.
