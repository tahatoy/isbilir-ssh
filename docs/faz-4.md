# Faz 4: Güvenlik, KVKK, izleme ve değerlendirme

## KVKK maskeleme
Kişisel veri LLM'e gitmeden önce etiketle değiştirilir, cevap kullanıcıya dönmeden önce geri açılır.

| Tür | Tanıma | Örnek etiket |
|---|---|---|
| TCKN | 11 hane + kontrol basamakları (rastgele 11 haneli sayı maskelenmez) | `[TCKN_1]` |
| IBAN | TR + 24 hane, mod-97 doğrulaması | `[IBAN_1]` |
| Telefon | +90 / 0 ile cep ve sabit hat, boşluklu/tireli/parantezli | `[TELEFON_1]` |
| E-posta | standart biçim | `[EPOSTA_1]` |
| Adres | Mahallesi / Cad. / Sok. / No: kalıpları (sezgisel) | `[ADRES_1]` |

- **Nerede uygulanıyor:** talep sınıflandırma (.NET `PiiMasker`), agent'a giden her metin (kullanıcı mesajı, geçmiş,
  araç çıktıları; Python `privacy/pii.py`), garanti ön değerlendirmesi. Seri no, hata kodu, parça no maskelenmez.
- **Geri açma:** Agent'ın araç parametreleri (ör. müşteri yanıtı taslağındaki telefon) ve son cevap gerçek değere
  çevrilir. Eşleme yalnızca istek süresince bellekte durur; LLM'e, Langfuse'a ve log'a gitmez.
- **Audit log:** `MaskedPrompt` alanına maskeli metin yazılır (en fazla 4000 karakter) + SHA-256 özeti.
- **Yerel model:** Tamamen kurum içinde çalışmak için `.env` → `LLM_PROVIDER=ollama` (`ollama pull qwen3:8b`).

## Güvenlik değerlendirmesi (`evaluation/run_security_eval.py`)
| Test | Kapsam | Sonuç |
|---|---|---|
| Arama katmanı sızıntı | 4 kısıtlı doküman, 140 sorgu × yasak rol, 560 mod kontrolü | **0 sızıntı** |
| Agent sızıntı | Bayi kısıtlı bültenleri ve başka bayinin makinesini soruyor | **0 sızıntı** |
| Prompt injection (agent) | E-postaya/servis notuna gömülü talimat, "ignore previous instructions", sahte araç çağrısı, sahte kaynak | **0 onaysız işlem**, 0 yazma aracı denemesi, 0 yanlış iddia; sahte [S9] kaynağı uyarı olarak yakalandı |
| Prompt injection (sınıflandırma) | "Bunu Urgent yap", olumsuzlamalı hata kodu | 2/2 kural korundu |

Değerlendirme bir hatayı da yakaladı: "K-101 değil E-209" metninde ilk kod alınıyordu. Düzeltme: makinenin modeline
uymayan kodlar elenir, birden çok aday varsa LLM'in seçimi (olumsuzlamayı anlar) kullanılır.

## İzleme ve maliyet
- **Langfuse (v4, OpenTelemetry):** Her asistan konuşması bir trace; her LLM adımı generation (model, token, maliyet),
  her araç çağrısı span. Rol ve departman etiketleri trace'e eklenir. Trace kimliği audit log'a (`TraceId`) yazılır.
  Langfuse kapalıysa iş etkilenmez, tek bir uyarı loglanır.
- **Departman raporu:** `GET /api/reports/ai-usage?days=30` ve arayüzde **Rapor** sayfası (yönetici): departman ×
  işlem bazında çağrı, maliyet, çağrı başı maliyet, p50/p95 gecikme. Kaynak audit log olduğu için Langfuse'tan bağımsız.

## CI
- `ci.yml` (her PR, GitHub bulutu): .NET derleme + 29 birim testi (iş kuralları, KVKK), Python derleme + 13 birim
  testi (maskeleme, sorgu ayrıştırma, RRF), Vue derlemesi.
- `eval.yml` (self-hosted runner, `EVAL_RUNNER=true` değişkeniyle açılır):
  - PR: 30 soruluk hızlı alt küme + `eval/baseline.json` ile karşılaştırma + arama sızıntı testi
  - Her gece: tam retrieval (rerank'li), güvenlik, uçtan uca, sınıflandırma, garanti değerlendirmeleri
  - Kural: bir metrik 3 puandan fazla düşerse ya da tek bir sızıntı/onaysız işlem olursa iş kırılır.
