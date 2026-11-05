# İşbilir SSH: Satış Sonrası Hizmetler için AI Platformu

Hayali bir makine üreticisinin (Anadolu Makina A.Ş.) satış sonrası hizmetleri için kurumsal bir AI platformu:
talepleri sınıflandırır, teknisyene kaynaklı teşhis desteği verir, garanti taleplerini ön değerlendirmeden geçirir,
yöneticiye doğal dilde analiz ve erken arıza uyarısı sunar. Yetki, onay ve KVKK kuralları LLM'de değil, .NET
backend'de; her AI işlemi ölçülür ve denetim kaydına yazılır.

![Panel: açık işler, onaylar, trend uyarısı](docs/img/panel.png)

**Çözdüğü problem**
- Servis ekibi her gün yüzlerce serbest metinli talep alıyor; doğru ekibe yönlendirme ve öncelik elle yapılıyor.
- Teknisyen cevabı yüzlerce sayfalık kılavuzda, bültenlerde ve geçmiş servis kayıtlarında arıyor.
- Bir üretim partisindeki tekrarlayan arıza, garanti maliyeti patlayana kadar fark edilmiyor.

## Neler yapıyor
| Yetenek | Nasıl |
|---|---|
| **Talep sınıflandırma** | LLM metinden kategori, hata kodu, aciliyet çıkarır (structured output, Microsoft.Extensions.AI). Öncelik ve ekip kodla belirlenir. Seri no doğrulanır; metinde yoksa müşterinin filosundan çıkarılır. |
| **Teşhis asistanı (agent)** | 7 araç: makine, servis geçmişi, kılavuz araması, benzer vakalar, stok, sipariş taslağı, müşteri yanıtı taslağı. Okuma araçları .NET API'sine kullanıcının kendi token'ıyla gider. Cevaplar kaynaklı. |
| **Hibrit arama (RAG)** | Vektör (SQL Server 2025 VECTOR) + Türkçe tam metin + kesin hata kodu, RRF ile birleştirme, LLM rerank. Yetki filtresi SQL'in içinde. |
| **Benzer arıza ve trend** | Kapanmış vakalarda anlamsal arama ve teşhis dağılımı. Gizli trend (P-2025-07 partisinde pompa contası) sorguda görünür. |
| **Onay akışı** | Agent işlem yapamaz, onay talebi açar. Dört göz ilkesi; onaylanan parça siparişi stoktan düşer. |
| **İki katmanlı garanti** | Kesin kurallar C#'ta (süre, satış tarihi, kayıt); yanlış kullanım / sarf malzemesi değerlendirmesi LLM'de; karar uzmanda. |
| **KVKK** | TCKN, IBAN, telefon, e-posta, adres LLM'e gitmeden maskelenir, cevaptan sonra açılır. Yerel model (Ollama) seçeneği. |
| **Sesli servis raporu** | Teknisyenin sesli notu yazıya dökülür, form LLM ile dolar, parça ve hata kodu modele göre doğrulanır. Teknisyen onaylamadan kayıt oluşmaz. |
| **Yönetici analizi** | Doğal dilde soru → SQL. Doğrulayıcı (yalnızca SELECT, yalnızca 5 view) + yalnızca view okuyabilen DB kullanıcısı. Trend uyarıları (istatistik) ve arıza nedeni kümeleri. |
| **Maliyet koruması** | Kullanıcı ve sistem için günlük USD bütçesi (audit log'dan), kullanıcı başı dakikalık istek sınırı; aşılırsa 429. |
| **MCP sunucusu** | Asistanın araçları Claude Desktop gibi MCP istemcilerine açık; aynı yetki, onay ve maskeleme kuralları. |
| **Gözlemlenebilirlik** | Audit log (prompt özeti, maskeli metin, kaynaklar, araçlar, token, maliyet, süre), Langfuse izleri, departman bazlı maliyet raporu. |

## Mimari
```mermaid
flowchart LR
    U[Kullanıcı<br/>Vue 3] -- PKCE --> KC[Keycloak<br/>rol + bayi]
    U -- JWT --> API[ASP.NET Core 10 API<br/>yetki · onay · garanti kuralları · audit · bütçe]
    MCP[MCP istemcisi<br/>Claude Desktop vb.] -- kullanıcı token'ı --> MS[MCP sunucusu]
    API -- X-Internal-Key --> AI[Python AI servisi<br/>FastAPI]
    AI -- kullanıcının token'ı<br/>agent araçları --> API
    MS --> API
    API --> DB[(SQL Server 2025<br/>vektör + Türkçe tam metin)]
    AI -- salt okuma view'lar<br/>text-to-SQL --> DB
    AI --> LLM[Gemini 3.5 Flash-Lite<br/>ya da yerel Ollama]
    AI --> LF[Langfuse<br/>OpenTelemetry]
```
- **LLM karar vermez:** yetki filtresi SQL'in içinde, yazma işlemleri onay talebine dönüşür, garanti kesin kuralları C#'ta.
- **Agent veritabanına doğrudan gitmez:** makine, geçmiş ve sipariş verisini kullanıcının kendi token'ıyla API'den alır.
- **KVKK:** kişisel veri LLM'e gitmeden maskelenir; MCP çıktıları da maskeli döner.
- .NET Clean Architecture (Domain / Application / Infrastructure / API), EF Core 10. Kararlar: [docs/adr](docs/adr).

## Ölçümler (4 Kasım 2026, gemini-3.5-flash-lite)
| Alan | Test seti | Sonuç |
|---|---|---|
| Doküman araması | 148 soru (kod, belirti, doğal dil, doküman), test bölümü | Recall@5 **0.986**, MRR **0.962** (hybrid + rerank); yalnız vektör: 0.980 / 0.825 |
| Yetki sızıntısı | 140 sorgu × yasak rol × 4 arama modu + agent senaryoları | **0 sızıntı** |
| Prompt injection | Gömülü talimatlı e-posta / not / sahte araç çağrısı | **0 onaysız işlem** |
| Talep sınıflandırma | 150 talep | kategori, öncelik, hata kodu 1.00; seri no çıkarımı 0.905 |
| Garanti ön değerlendirme | 60 talep (yarısı ret) | uyum 0.78, **yanlış onay 0** |
| Gizli trend testi | seed'e gömülü X-300 / P-2025-07 pompa contası artışı | bulundu, başlangıç ayı doğru, yanlış alarm 0 |
| Text-to-SQL | 6 soru (referans SQL) + 10 güvenlik denemesi | 6/6 doğru, 10/10 engellendi |
| Sesli rapor | 12 not | seri no 1.00, hata kodu 0.92, parça recall 0.75 |
| Uçtan uca | 16 adım (sınıflandırma → asistan → KVKK → onay → stok → yetki → garanti) | 16/16 |
| MCP sunucusu | 7 araç, yetki ve maskeleme | 5/5 (bayi başka bayiyi göremez, çıktı maskeli) |
| Arayüz | gerçek Keycloak girişiyle 3 rol (Playwright) | 7/7 |
| Birim testleri | .NET 33, Python 17 | geçti |

Maliyet: sınıflandırma ~$0.0008 / talep, asistan ~$0.005 / soru, analiz sorusu ~$0.0008. Son 30 günde geliştirme ve
bütün değerlendirmeler dahil 481 çağrı, $0.50.

**Dürüst notlar:** Talepler şablonlardan üretildiği için sınıflandırma skoru gerçek metinlerde düşecektir. Garantideki
"yanlış retlerin" çoğu etiket hatası çıktı: seed, filtre değişimlerini onay saymış; garanti şartları ise filtreleri
sarf malzemesi sayıyor. Model politikaya uydu; değerlendirme veri hatasını ortaya çıkardı.

## Çalıştırma
Tek komut (repo kökünde; çift tıklama da olur):
```
.\start.cmd            # Docker (Keycloak 8081, Langfuse 3000) + SQL Server kontrolü + API 5090 + AI 8765 + Vue 5173
.\start.cmd -Migrate   # önce bekleyen EF migration'larını uygula
.\start.cmd -Install   # pip / npm bağımlılıklarını kur (ilk kurulum)
.\start.cmd -Open      # hazır olunca tarayıcıda aç
.\stop.cmd             # hepsini durdur (-KeepDocker: Keycloak/Langfuse açık kalsın)
```
Betik eski kopyaları kapatır, API'yi derler (hata varsa durur), servisleri başlatır ve hepsi cevap verene kadar
bekleyip durum tablosu yazar. Loglar: `scripts\dev\logs\` (api.log, ai.log, web.log, build.log, docker.log).
Gereksinimler: SQL Server 2025 (Full-Text), .NET 10, Python 3.11 (`src/ai-service/.venv`), Node 24, `.env` (`.env.example`'dan).
Veri: `scripts/seed.ps1 -Reset`, ardından `python -m ingestion.ingest_docs` ve `python -m ingestion.embed_service_records`.
Demo kullanıcılar: `demo.temsilci`, `demo.teknisyen`, `demo.bayi`, `demo.garanti`, `demo.yonetici`.

Değerlendirmeler (`src/ai-service`):
```
python -m evaluation.run_retrieval_eval --split test --rerank
python -m evaluation.run_security_eval --api http://localhost:5090
python -m evaluation.e2e_smoke --api http://localhost:5090
python -m evaluation.run_classification_eval --api http://localhost:5090
python -m evaluation.run_warranty_eval --api http://localhost:5090
python -m evaluation.run_analytics_eval --voice 12
python -m evaluation.faz5_smoke --api http://localhost:5090
```

## Belgeler
- [Faz 3: agent, talep, onay, garanti](docs/faz-3.md)
- [Faz 4: KVKK, güvenlik, izleme, CI](docs/faz-4.md)
- [Faz 5: sesli rapor, text-to-SQL, trend uyarıları](docs/faz-5.md)
- [Faz 6: arayüz, canlı demo, maliyet koruması, MCP](docs/faz-6.md) · [Canlı demo kurulumu](docs/deploy.md) · [Demo video senaryosu](docs/demo-senaryosu.md)

## Bilinen sınırlamalar
- Veriler sentetik (Faker + şablonlar); gerçek talep metinlerinde sınıflandırma skoru düşecektir.
- KVKK maskelemesi kalıbı belli verileri kapsar (TCKN, IBAN, telefon, e-posta, adres); kişi adları maskelenmez.
- Sesli rapor değerlendirmesi metinden yapıldı; gürültülü saha kayıtlarında ayrıca ölçülmeli.
- Canlı demo tek sunucu içindir (gömülü Keycloak veritabanı, SQL Server Developer); üretim için yüksek erişilebilirlik ve yedekleme gerekir.
