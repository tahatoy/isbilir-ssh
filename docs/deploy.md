# Canlı demo kurulumu

Tek bir Linux sunucusunda (4 vCPU, 8 GB RAM yeterli; ör. Hetzner CX32, Azure B4ms) tüm sistem Docker Compose ile
çalışır. Dışarıya yalnızca Caddy açılır; HTTPS sertifikası otomatik alınır.

```
İnternet ──443──► Caddy ─┬─ /         → web (nginx, Vue derlemesi)
                         ├─ /api/*    → api (.NET 10)  ──► ai (FastAPI) ──► Gemini
                         └─ /auth/*   → keycloak
                           api, ai ──► sqlserver (2025 + Full-Text, yedekten açılır)
```

## 1. Yerelde hazırlık (Windows)
```powershell
.\scripts\demo\export-db.ps1                          # deploy\backup\isbilir.bak + isbilir.names
.\scripts\demo\make-demo-realm.ps1 -DemoPassword "<demo şifresi>"   # deploy\keycloak\isbilir-realm.json
Copy-Item deploy\.env.demo.example deploy\.env        # doldurun
```
- Veritabanı yedeği seed verisini, dokümanları ve embedding'leri içerir; sunucuda yeniden üretmeye (ve embedding
  ücreti ödemeye) gerek kalmaz.
- Realm dosyasında yalnızca `demo.*` kullanıcıları kalır, yönlendirme adresi `${DEMO_URL}` olur.
- Demo şifresini README'ye ya da başvuru metnine yazacaksanız yerel şifrenizden farklı olsun.

## 2. LLM maliyet sınırları
Üç katman var, üçünü de kullanın:
1. **Sağlayıcı:** Google AI Studio'da demo için ayrı bir proje ve anahtar açın, aylık harcama limiti koyun (ör. 5 $).
2. **Sistem bütçesi:** `AI_BUDGET_GLOBAL_DAILY_USD` (varsayılan demo: 3 $/gün). Dolunca AI uçları 429 döner,
   arayüzün geri kalanı çalışır.
3. **Kullanıcı bütçesi ve sıklık:** `AI_BUDGET_USER_DAILY_USD` (0.25 $/gün), `AI_RATE_PER_MINUTE` (10/dk).
   Tutarlar audit log'daki gerçek maliyetlerden hesaplanır.

## 3. Sunucuda
```bash
git clone https://github.com/<kullanıcı>/isbilir-ssh && cd isbilir-ssh/deploy
# yerelden kopyalayın: deploy/.env, deploy/backup/, deploy/keycloak/isbilir-realm.json
docker compose -f docker-compose.demo.yml up -d --build
docker compose -f docker-compose.demo.yml logs -f sqlserver   # "Geri yükleme tamamlandı." bekleyin
```
DNS'te `DEMO_HOST` için A kaydı sunucuyu göstermeli (Caddy sertifikayı ilk istekte alır).

Kontrol: `https://DEMO_HOST/health` → `{"status":"ok"}`, ardından arayüzde `demo.yonetici` ile giriş.

## Güncelleme ve kapatma
```bash
git pull && docker compose -f docker-compose.demo.yml up -d --build   # yeni sürüm
docker compose -f docker-compose.demo.yml down                         # durdur (veriler volume'da kalır)
```

## Notlar
- SQL Server `Developer` sürümüyle çalışır: portföy/demo için uygundur, ticari kullanımda lisans gerekir.
- Uygulama veritabanına `sa` ile değil `isbilir_app` login'iyle bağlanır (okuma/yazma, şema değiştiremez).
  Text-to-SQL ayrıca yalnızca view okuyabilen `isbilir_analytics` kullanıcısıyla çalışır.
- Keycloak demo için gömülü veritabanı (`dev-file`) kullanır; realm her açılışta dosyadan gelir.
- Langfuse isteğe bağlıdır: Langfuse Cloud anahtarlarını `.env`'e yazarsanız izler oraya gider.
- İmajların derlenmesi CI'da da kontrol edilir (`.github/workflows/ci.yml` → `docker` işi).
