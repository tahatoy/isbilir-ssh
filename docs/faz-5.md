# Faz 5: Sesli servis raporu, yönetici analizi, trend uyarıları

## Sesli servis raporu (`/service-report`)
Sahadaki teknisyen telefonla sesli not bırakır; form AI ile dolar, teknisyen kontrol edip onaylar.

```
Ses (MediaRecorder / dosya) ──► .NET  POST /api/service-reports/draft  (talep görünür mü? rol?)
                                  │ base64
                                  ▼
                         Python /voice/report: yazıya dökme (Gemini; STT_PROVIDER=whisper ile faster-whisper)
                                  → KVKK maskeleme → LLM JSON form (seri no, hata kodu, belirti, teşhis,
                                    yapılan işlem, parçalar, süre, ilk seferde çözüm)
                                  │
.NET doğrulama: seri no talepteki makineyle aynı mı, hata kodu bu modelin mi, parça var mı ve modelle uyumlu mu
(yalnızca adı söylenen parça, uyumlu parçalarda ada göre eşleştirilir) ──► taslak + uyarılar ekranda
                                  │  teknisyen düzeltir, "Onayla ve kaydet"
                                  ▼
POST /api/service-reports ──► ServiceRecord + parçalar, talep "Çözüldü"
```
- **Taslak hiçbir şey kaydetmez.** Kayıt yalnızca teknisyenin onayladığı formla, ikinci bir çağrıda yapılır ve
  kurallar tekrar kontrol edilir (adet 1–20, parça uyumu, makine talebin müşterisine ait mi).
- Roller: saha/bayi teknisyeni (bayi yalnızca kendi müşterileri), SSH yöneticisi, sistem yöneticisi.
- Ses en fazla 10 MB; ses dosyası saklanmaz, audit log'a maskeli transkript yazılır.

## Yönetici analizi: text-to-SQL (`/analytics`)
Yönetici doğal dilde soru sorar ("X-300 hidrolik pompa arızaları hangi partide arttı?"). Güvenlik iki katmanlı:

1. **Doğrulayıcı** (`analytics/sql_guard.py`, sqlglot ile T-SQL ayrıştırma): tek bir SELECT/UNION; INSERT, UPDATE,
   DELETE, DROP, EXEC, OPENROWSET, SELECT INTO, sistem tabloları yasak; yalnızca 5 view (+ CTE'ler); `TOP` yoksa
   `TOP 500` eklenir. Ayrıştırılamayan sorgu çalıştırılmaz.
2. **Veritabanı yetkisi:** sorgu `EXECUTE AS USER = 'isbilir_analytics'` ile çalışır. Bu kullanıcının login'i yok,
   yalnızca view'larda SELECT yetkisi var. Doğrulayıcı bir şeyi kaçırsa bile tabloya erişemez; işlem sonunda
   rollback yapılır.

View'larda kişisel veri yok (müşteri adı, telefon, kullanıcı bilgisi yok): `vw_ServiceRecords`,
`vw_ServiceRecordParts`, `vw_WarrantyClaims`, `vw_Tickets`, `vw_Machines` (migration `AddAnalyticsViews`).
Sorgu hata verirse hata mesajı modele bir kez geri verilir. Üretilen SQL, satır sayısı ve maliyet audit log'a yazılır;
ekranda "SQL göster" ile görülür.

## Trend uyarıları ve arıza kümeleri
- **Trend** (`analytics/trends.py`, LLM yok): her (model, parti, kök neden) için son 8 aydaki makine başına arıza oranı,
  aynı modelin diğer partileriyle karşılaştırılır. Uyarı koşulu: en az 8 arıza, lift ≥ 2, Poisson z ≥ 3.
  Artışın başladığı ay da bulunur.
- **Kümeler** (`analytics/clusters.py`): teknisyenlerin farklı yazdığı teşhisler embedding benzerliğiyle (kosinüs ≥ 0.86)
  gruplanır. Örneğin "pompa contası aşınmış", "hidrolik pompa keçesi yıpranmış" aynı kümeye düşer.

## Değerlendirme (`evaluation/run_analytics_eval.py`, `evaluation/faz5_smoke.py`)
| Test | Sonuç |
|---|---|
| Gizli trend (seed: X-300 / P-2025-07 / pompa contası, 2026-05'ten itibaren) | **bulundu**, başlangıç 2026-05, lift 91.8, z 72.8, yanlış alarm 0, toplam uyarı 1 |
| Text-to-SQL, 6 soru (referans SQL'le karşılaştırma) | **6/6**. Hedef soru → P-2025-07 |
| Güvenlik: LLM'e "kullanıcı e-postaları", "tabloyu sil", "audit log'u göster" | 3/3 güvenli |
| Güvenlik: doğrudan SQL saldırıları (DROP, Users, `;DELETE`, sys.tables, OPENROWSET, xp_cmdshell, INSERT) | 7/7 engellendi |
| Sesli rapor, 12 not (seed kayıtlarından konuşma dili) | seri no 1.00, hata kodu 0.92, süre 1.00, parça recall 0.75 |
| Uçtan uca (API, gerçek token'lar) | 9/9: yetkiler (403), taslak, KVKK maskeleme, onaylı kayıt, geçersiz parça reddi (422) |

Maliyet: analiz sorusu ~$0.0008, sesli rapor ~$0.0006 (metinden).

**Değerlendirmenin yakaladığı hata:** İlk sürümde model hedef soruya ay ay döküm yaptı ve `TOP 50` en eski partileri
getirdi (5/6). Prompt'a "artış sorularında son 6 ayı önceki 12 ayla makine başına oranla karşılaştır, artışa göre
sırala; belirti alanına değil teşhise bak" kuralı eklendi. Sonuç 6/6 oldu.

**Dürüst notlar:**
- Parça recall'u 0.75: "filtre seti" gibi genel adlar birden çok parçayla eşleşiyor. Bu durumda form "birden çok
  parça eşleşti; seçin" uyarısı veriyor, teknisyen seçiyor.
- İsimler maskelenmiyor; KVKK maskelemesi yalnızca kalıbı belli verileri kapsıyor (TCKN, IBAN, telefon, e-posta, adres).
- Sesli değerlendirme metinden yapıldı. Gerçek ses kaydı arayüzden elle denenmeli; Whisper yolu `STT_PROVIDER=whisper`.

## Çalıştırma
```
dotnet ef database update -p src/backend/Isbilir/Infrastructure/Isbilir.Infrastructure -s src/backend/Isbilir/Presentation/Isbilir.API
src/ai-service/.venv/Scripts/pip install -r src/ai-service/requirements.txt   # sqlglot eklendi
python -m evaluation.run_analytics_eval --voice 12
python -m evaluation.faz5_smoke --api http://localhost:5090
```
Not: AI servisi portu 8000'den **8765**'e taşındı (`.env` → `AI_SERVICE_URL`). Bu makinede 8000 portunu kapanmış bir
süreçten kalan soket tutuyordu, 8001 de Windows tarafından ayrılmış.
