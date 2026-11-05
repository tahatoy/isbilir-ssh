# Faz 6: Arayüz, canlı demo, maliyet koruması, MCP

## Arayüz
Menülü bir uygulama kabuğu ve rol bazlı bir panel eklendi.

![Panel](img/panel.png)

- **Kenar menüsü:** Operasyon (Panel, Talepler, Sesli servis raporu, Teşhis asistanı), Karar ve onay (Onaylar,
  Garanti; bekleyen sayılarıyla), Yönetim (Analiz ve trendler, AI kullanımı). Rolün göremediği öğe çizilmez;
  asıl kontrol API'de. Dar ekranda menü açılır kapanır.
- **Panel (`GET /api/dashboard`):** açık talep, yüksek/acil, sınıflandırılmamış, onay bekleyen, garanti kararı
  bekleyen, ilk seferde çözüm oranı (30 gün); son 30 günün talep grafiği; kategoriye göre açık talepler; öncelikli
  talepler; en sık hata kodları (90 gün). Sayılar kullanıcının veri kapsamıyla hesaplanır (bayi yalnızca kendi
  bayisini görür); AI maliyeti yalnızca yöneticiye gösterilir.
- **Saha uyarısı:** yöneticinin panelinde trend uyarısı ayrı bir şeritle gösterilir; analiz sayfasında aylık seyir
  grafiğiyle.
- **Tasarım:** grafit kenar menüsü, çelik grisi zemin, tek vurgu rengi sinyal sarısı (uyarı, aktif menü);
  göstergeler IBM Plex Sans Condensed ile pano gibi okunur. Grafikler kütüphanesiz (CSS/SVG).

## Maliyet ve kötüye kullanım koruması
AI çağrısı yapan 8 uç (`[AiBudget, EnableRateLimiting("ai")]`):
| Koruma | Ayar | Davranış |
|---|---|---|
| Kullanıcı günlük bütçesi | `AI_BUDGET_USER_DAILY_USD` | audit log'daki bugünkü maliyet toplamı limiti geçerse 429 |
| Sistem günlük bütçesi | `AI_BUDGET_GLOBAL_DAILY_USD` | tüm kullanıcıların toplamı; önce bu kontrol edilir |
| İstek sıklığı | `AI_RATE_PER_MINUTE` | kullanıcı (token `sub`) başına sabit pencere |

Geliştirmede kapalı (0), çünkü değerlendirme betikleri yüzlerce çağrı yapar; demo ortamında açık (0.25 $ / 3 $ / 10).
Karar fonksiyonu (`AiBudgetPolicy`) birim testli. Ayrı bir sayaç tutulmaz: maliyet zaten her çağrıda audit log'a
yazılıyor.

## Canlı demo
`deploy/` klasörü: API, AI servisi, web (nginx) ve SQL Server 2025 + Full-Text imajları, Caddy (otomatik HTTPS),
`docker-compose.demo.yml`. Veritabanı yerel yedekten açılır (embedding'ler hazır gelir), Keycloak demo kullanıcılarıyla
realm dosyasından. Adım adım: [deploy.md](deploy.md). İmajların derlenmesi CI'da kontrol ediliyor.

API'ye eklenenler: `Keycloak:MetadataAddress` (Docker'da anahtarlar iç ağdan, issuer dış adres), `/health`,
`HTTPS_REDIRECT=false` (TLS'i Caddy sonlandırır).

## MCP sunucusu (`src/ai-service/mcp_server`)
Asistanın 7 aracı MCP üzerinden Claude Desktop gibi istemcilere açık. Web asistanıyla aynı kurallar: çağrılar
kullanıcının token'ıyla API'ye gider, yazma araçları onay talebi açar, çıktılar istemciye dönmeden KVKK
maskelemesinden geçer (dış LLM'e kişisel veri gitmez). Kurulum modül açıklamasında.

## Doğrulama (4 Kasım 2026)
| Test | Sonuç |
|---|---|
| Arayüz (Playwright, gerçek Keycloak girişi, 3 rol: panel, talepler, asistan, trend uyarısı, onaylar, rapor, garanti) | 7/7 |
| Uçtan uca API (16 adım) | 16/16 |
| Faz 5 uçtan uca | 9/9 |
| MCP (araç listesi, makine, kılavuz araması, bayi yetkisi, maskeleme) | 5/5 |
| Birim testleri | .NET 33 (yeni: bütçe politikası 4), Python 17 |
| Docker imajları (api, ai, web, sqlserver) | derlendi |

## Bu fazda bulunan ve düzeltilen hatalar
- Arayüz `.env.local` yüzünden Visual Studio'nun 5080 API'sine bağlanıyordu; `start.cmd` artık `VITE_API_URL`'i
  5090'a ayarlıyor (ortam değişkeni önceliklidir).
- API'nin Keycloak'tan anahtar okuması Windows'ta `localhost` → IPv6 denemesi yüzünden ~20 sn sürüyordu; yerelde
  127.0.0.1 kullanılıyor.

## Kalanlar (elle)
- Demo videosu: senaryo [demo-senaryosu.md](demo-senaryosu.md).
- LinkedIn yazıları: taslaklar [linkedin.md](linkedin.md).
- Sunucu kiralama ve DNS kaydı.
