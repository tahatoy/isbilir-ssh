# Faz 3: Agent, talep karşılama, onay akışı ve garanti

Bu fazda üç MVP senaryosu uçtan uca çalışır hale geldi: talep sınıflandırma, teşhis asistanı (agent) ve
iki katmanlı garanti kontrolü. Hepsi insan onayı ve denetim kaydıyla birlikte.

## Mimari

```
Vue (5173) ──Keycloak PKCE──► .NET API ──► SQL Server
                                │  ▲
                 X-Internal-Key │  │ kullanıcının KENDİ token'ı (araçlar)
                                ▼  │
                          Python AI servisi (8000) ──► Gemini / Ollama
```

- **Yetki tek yerde (.NET).** Agent'ın araçları veritabanına doğrudan gitmez; .NET API'sine isteği yapan
  kullanıcının token'ıyla gelir. Bayi teknisyeni başka bayinin makinesini asistana da soramaz (404).
- **LLM dili anlar, kurallar kodda.** Talepte öncelik ve ekip, garanti süresinde karar, onay yetkileri
  C# kodunda ve birim testli. LLM yalnızca yoruma açık kısımları yapar.
- **Yazma işlemi = onay talebi.** Agent sipariş veremez, müşteriye mesaj gönderemez; `ApprovalRequests`
  tablosuna talep açar. Dört göz ilkesi: talebi açan onaylayamaz. Onaylanan parça siparişi stoktan düşer.
- **Her AI işlemi audit log'da:** prompt özeti (SHA-256), kaynaklar, araç çağrıları, model, token, maliyet, süre.

## Bileşenler

| Yer | Dosya | Görev | C# karşılığı |
|---|---|---|---|
| .NET | `Features/Tickets/TicketService.cs`, `TicketRules.cs` | Sınıflandırma: LLM çıkarımı + seri no / hata kodu doğrulama + öncelik/ekip kuralları | — |
| .NET | `Infrastructure/Ai/LlmTicketExtractor.cs` | `IChatClient.GetResponseAsync<T>()` ile structured output | Microsoft.Extensions.AI |
| .NET | `Features/Approvals/*` | Onay akışı, `ApprovalPolicy` (kim talep eder, kim onaylar) | — |
| .NET | `Features/WarrantyClaims/*` | 1. katman `WarrantyRules` (kod) → 2. katman AI servisi | — |
| .NET | `Features/Assistant/AssistantService.cs` | Agent çağrısı, audit log | — |
| Python | `agent/loop.py`, `agent/tools.py` | Araç kullanan döngü (ReAct), 7 araç | `FunctionInvokingChatClient` |
| Python | `common/llm.py` | OpenAI uyumlu istemci: Gemini ya da Ollama | `IChatClient` |
| Python | `warranty/assess.py` | Yanlış kullanım / sarf malzemesi değerlendirmesi | — |
| Vue | `src/web` | Talepler, teşhis asistanı, onaylar, garanti ekranları | — |

## Çalıştırma

```
scripts\dev\start-services.cmd        # API (5090), AI servisi (8000), Vue (5173) arka planda
scripts\dev\stop-services.cmd
```
Visual Studio'dan çalıştırıyorsanız API 5080'de açılır; Vue için `src/web/.env.local` içinde `VITE_API_URL` ayarlanır.
Demo kullanıcılar: `demo.temsilci`, `demo.teknisyen`, `demo.bayi`, `demo.garanti`, `demo.yonetici` (şifre `.env`).

Yerel model (ücretsiz, veri dışarı çıkmaz): `ollama pull qwen3:8b`, ardından `.env` içinde `LLM_PROVIDER=ollama`.

## Testler ve ölçümler (4 Kasım 2026, gemini-3.5-flash-lite)

| Test | Komut | Sonuç |
|---|---|---|
| Birim testleri (iş kuralları) | `dotnet test src/backend/Isbilir/Tests/Isbilir.UnitTests` | 23/23 |
| Uçtan uca senaryolar | `python -m evaluation.e2e_smoke --api http://localhost:5090` | 14/14 |
| Arayüz duman testi (gerçek Keycloak girişi, Chrome) | `npm run test:ui` (src/web) | 4/4 |
| Talep sınıflandırma (test, n=150) | `python -m evaluation.run_classification_eval` | kategori 1.00, öncelik 1.00, hata kodu 1.00, seri no (metinde) 1.00, seri no çıkarımı 0.905 |
| Garanti ön değerlendirme (n=60, yarısı ret) | `python -m evaluation.run_warranty_eval` | uyum 0.78, **yanlış onay 0**, yanlış ret 10, incelemeye bırakılan %5 |

Maliyet: sınıflandırma talep başına ~$0.0008, asistan sorusu ~$0.005.

### Sonuçları dürüst okumak
- **Sınıflandırmanın %100 çıkması verinin sentetik olmasındandır.** Seed talepleri şablonlardan üretildi;
  gerçek, dağınık müşteri metinlerinde skor düşer. Faz 4'te elle yazılmış, kısaltmalı ve yazım hatalı talepler
  eklenecek. Yine de mimari kazanç gerçek: öncelik ve ekip kodla belirlendiği için LLM yanılsa bile kurala aykırı
  yönlendirme olmaz.
- **Garantideki 10 "yanlış ret"in 8'i aslında etiket çelişkisi.** Seed üreticisi filtre ve separatör değişimlerini
  "onay" olarak etiketlemiş, oysa `garanti-sartlari.md` filtreleri sarf malzemesi sayıyor ve kapsam dışı bırakıyor.
  Model politikaya uydu. Değerlendirme bir veri hatasını ortaya çıkardı; 2 vaka (yanlış yağ çıkarımı, belirsiz kablo
  hasarı) gerçek model hatası. En riskli hata türü olan **yanlış onay sıfır**.

## Bilinen eksikler (Faz 4'e devreden)
- KVKK maskeleme (audit log'da `MaskedPrompt` şimdilik boş, yalnızca özet saklanıyor).
- Prompt injection test seti, Langfuse izleme, CI'da LLM'li değerlendirme.
- Müşteri yanıtı onaylandığında e-posta gönderimi (entegrasyon kapsam dışı; onaylı metin saklanıyor).
