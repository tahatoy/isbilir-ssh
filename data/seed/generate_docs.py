"""Adım 1.5e: Servis dokümanlarının Gemini ile üretilmesi.

Faz 2'deki RAG'in üzerinde çalışacağı dokümanları üretir ve data/docs/ altına
Markdown olarak yazar. Hata kodu, neden ve parça bilgileri LLM'e bırakılmaz:
katalogdan birebir alınır. LLM yalnızca anlatımı yazar (belirtiler, kontrol
adımları, bakım ve emniyet metinleri). Böylece dokümanlar katalogla ve servis
kayıtlarıyla tutarlı kalır.

Her dosyanın başında YAML front matter vardır: başlık, tür, model, erişim
rolleri (allowed_roles), sürüm. Yetki filtresi Faz 2'de bu alana dayanacak.

Kullanım (repo kökünden):
    src/ai-service/.venv/Scripts/python data/seed/generate_docs.py           # eksik dosyaları üretir
    src/ai-service/.venv/Scripts/python data/seed/generate_docs.py --force   # hepsini yeniden üretir
    src/ai-service/.venv/Scripts/python data/seed/generate_docs.py --only X-300

Üretilen dokümanlar repoya commit'lenir: LLM çıktısı her seferinde farklı
olduğu için doküman seti sabit tutulur, yeniden üretim bilinçli bir karardır.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

import yaml
from dotenv import load_dotenv

from generate_master import load_catalog

HERE = Path(__file__).parent
REPO_ROOT = HERE.parents[1]
DOCS = REPO_ROOT / "data" / "docs"

ALL_ROLES = ["CustomerRep", "FieldTechnician", "DealerTechnician", "WarrantySpecialist", "SshManager", "SystemAdmin"]
INTERNAL_ROLES = ["CustomerRep", "FieldTechnician", "WarrantySpecialist", "SshManager", "SystemAdmin"]
TECHNICAL_INTERNAL = ["FieldTechnician", "WarrantySpecialist", "SshManager", "SystemAdmin"]
WARRANTY_ROLES = ["WarrantySpecialist", "SshManager", "SystemAdmin"]

SEVERITY_TR = {"Low": "Düşük", "Medium": "Orta", "High": "Yüksek", "Critical": "Kritik"}

SYSTEM_PROMPT = (
    "Sen Anadolu Makina A.Ş.'nin teknik dokümantasyon ekibinde çalışan deneyimli bir servis mühendisisin. "
    "Türkçe, açık, kısa cümlelerle ve saha teknisyeninin uygulayabileceği somutlukta yazarsın. "
    "Sana verilen bilgilerin dışına çıkmazsın: yeni hata kodu, parça numarası, tork değeri veya ölçü uydurmazsın. "
    "Bir değer bilmiyorsan genel ifade kullanırsın (örneğin 'üretici değerine göre'). "
    "Emniyet uyarılarını (enerji kesme, basınç boşaltma, kilitleme-etiketleme) gereken yerde mutlaka belirtirsin."
)

BULLETINS = [
    {"id": "TB-2024-01", "model": "X-100", "date": "2024-03-12", "roles": ALL_ROLES,
     "title": "Yağ separatör elemanı değişim periyodunun güncellenmesi",
     "brief": "Tozlu ortamlarda çalışan X-100 kompresörlerde yağ separatör elemanı (KP-1003) değişim periyodu "
              "kısaltıldı. K-104 (basınçlı havada yağ taşınması) şikayetleri bu ortamlarda daha sık görülüyor."},
    {"id": "TB-2024-02", "model": "X-300", "date": "2024-06-04", "roles": ALL_ROLES,
     "title": "Hidrolik yağ sınıfı zorunluluğu (HLP 46)",
     "brief": "X-300 preslerde yalnızca HLP 46 sınıfı hidrolik yağ (GN-9002) kullanılmalı. Farklı viskozitedeki "
              "yağlar E-207 (koç yavaş iniyor) ve E-201 (yağ sıcaklığı yüksek) arızalarına yol açıyor."},
    {"id": "TB-2024-03", "model": "H-500", "date": "2024-08-20", "roles": ALL_ROLES,
     "title": "İş mili aşırı ısınmasında soğutucu fanı kontrolü",
     "brief": "Yaz aylarında C-501 (iş mili aşırı ısınma) bildirimleri artıyor. İş mili rulmanı değiştirilmeden önce "
              "spindle soğutucu fanı (CN-5020) ve hava girişlerinin temizliği mutlaka kontrol edilmeli."},
    {"id": "TB-2024-04", "model": "P-200", "date": "2024-11-05", "roles": ALL_ROLES,
     "title": "Kaynak çenesi teflon bandı değişim periyodu",
     "brief": "P-203 (paket kaynağı açılıyor) arızalarının büyük kısmı yıpranmış teflon banttan (PK-2004) kaynaklanıyor. "
              "Yoğun vardiyalı işletmelerde teflon bandın periyodik değişimi öneriliyor."},
    {"id": "TB-2025-01", "model": "X-300", "date": "2025-02-18", "roles": ALL_ROLES,
     "title": "Işık perdesi hizalama ve temizlik prosedürü",
     "brief": "E-209 (ışık perdesi ihlali) kayıtlarının çoğunda arıza yok, lens kirliliği veya hizasızlık var. "
              "Işık perdesi (HP-3016) değiştirilmeden önce temizlik ve hizalama yapılmalı."},
    {"id": "TB-2025-02", "model": "H-500", "date": "2025-04-09", "roles": ALL_ROLES,
     "title": "Takım bağlama sorunlarında çekme pimi kontrolü",
     "brief": "C-503 (takım bağlanamıyor) arızalarında takım bağlama silindiri (CN-5004) değiştirilmeden önce "
              "çekme pimlerinin (CN-5005) aşınması ve hava basıncı kontrol edilmeli."},
    {"id": "TB-2025-03", "model": "X-100", "date": "2025-07-01", "roles": TECHNICAL_INTERNAL,
     "title": "Kontrol ünitesi yazılım güncellemesi (iç dağıtım)",
     "brief": "K-115 (kontrol ünitesi haberleşme hatası) arızalarının bir kısmı eski yazılım sürümünden kaynaklanıyor. "
              "Kontrol ünitesi ana kartı (KP-1019) değiştirilmeden önce yazılım güncellemesi denenmeli. "
              "Bu bülten yalnızca iç servis ekibine dağıtılır."},
    {"id": "TB-2025-04", "model": "P-200", "date": "2025-09-23", "roles": ALL_ROLES,
     "title": "Kaynak çenesi servo alarmında enkoder kablo yönlendirmesi",
     "brief": "P-211 (kaynak çenesi servo alarmı) arızalarının bir kısmı hareketli kısımda ezilen enkoder kablosundan "
              "kaynaklanıyor. Servo sürücü (PK-2019) veya motor (PK-2018) değiştirilmeden önce kablo kontrol edilmeli."},
    {"id": "IT-2025-05", "model": "X-300", "date": "2025-12-02", "roles": TECHNICAL_INTERNAL,
     "title": "İç teknik not: hidrolik basınç düşüklüğünde teşhis sırası",
     "brief": "E-204 (hidrolik basınç düşük) teşhisinde önerilen kontrol sırası: önce yağ seviyesi, sonra basınç "
              "emniyet valfi (HP-3006) ayarı, son olarak pompa contası (HP-3001). Gereksiz pompa sökümünü azaltmak "
              "amaçlanıyor. Yalnızca iç servis ekibi için."},
]


# ---------------------------------------------------------------- Gemini
class Gemini:
    def __init__(self, api_key: str, model: str, fallback_model: str | None = None):
        from google import genai
        from google.genai import types
        self._types = types
        # Zaman aşımı: yanıt gelmezse sonsuza kadar beklemek yerine hata verip tekrar dener (milisaniye).
        self._client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=180_000))
        self.model = model
        self.fallback_model = fallback_model
        self.used_models: set[str] = set()
        self.calls = 0

    def _generate(self, prompt: str, json_mode: bool, label: str = "") -> str:
        config = self._types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.4,
            response_mime_type="application/json" if json_mode else "text/plain",
        )
        failures = 0
        for attempt in range(8):
            model = self.model
            # Ana model art arda yoğunluk hatası verirse (503/429) yedek modele geç.
            if self.fallback_model and failures >= 3:
                model = self.fallback_model
            try:
                self.calls += 1
                t0 = time.perf_counter()
                print(f"    Gemini çağrısı {self.calls} [{model}]: {label} ...", end="", flush=True)
                response = self._client.models.generate_content(model=model, contents=prompt, config=config)
                if not response.text:
                    raise RuntimeError("Boş yanıt")
                print(f" {time.perf_counter() - t0:.0f} sn", flush=True)
                self.used_models.add(model)
                return response.text
            except Exception as exc:
                code = getattr(exc, "code", None)
                if code in (400, 401, 403, 404):
                    # İstek ya da yetki hatası: tekrar denemek işe yaramaz.
                    print(f"\n    HATA {code}: {str(exc)[:300]}")
                    raise
                failures += 1
                # Yoğunluk (503) ve kota (429) hatalarında daha uzun, rastgele kaydırılmış bekleme.
                base = 10 if code in (429, 503) else 3
                wait = min(90, base * 2 ** min(attempt, 4)) + random.uniform(0, 3)
                print(f"\n    uyarı: {code or exc.__class__.__name__}: {str(exc)[:120]} -> {wait:.0f} sn sonra tekrar")
                time.sleep(wait)
        raise RuntimeError("Gemini çağrısı 8 denemede başarısız oldu.")

    def text(self, prompt: str, label: str = "") -> str:
        return self._generate(prompt, json_mode=False, label=label).strip()

    def json(self, prompt: str, label: str = ""):
        return json.loads(self._generate(prompt, json_mode=True, label=label))


# ---------------------------------------------------------------- yardımcılar
def front_matter(meta: dict) -> str:
    return "---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).strip() + "\n---\n\n"


def write(path: Path, meta: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(front_matter(meta) + body.strip() + "\n", encoding="utf-8")
    print(f"  yazıldı: {path.relative_to(REPO_ROOT)}")


def likelihood(weight: float) -> str:
    label = "En olası" if weight >= 0.4 else "Olası" if weight >= 0.25 else "Daha az olası"
    return f"{label} (yaklaşık %{round(weight * 100)})"


def chunks(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i:i + size]


# ---------------------------------------------------------------- servis kılavuzu
def manual(model: dict, parts: dict, llm: Gemini) -> tuple[dict, str]:
    part_lines = "\n".join(f"- {p['part_no']}: {p['name']}" for p in parts.values()
                           if model["code"] in p["compatible_models"])
    intro = llm.text(
        f"{model['name']} ({model['code']}, kategori: {model['category']}) için servis kılavuzunun ilk "
        f"bölümlerini Markdown olarak yaz. Ana bileşenler: {', '.join(model['components'])}. "
        f"Garanti süresi: {model['warranty_months']} ay.\n\n"
        "Şu başlıkları kullan ve başka başlık ekleme:\n"
        "## 1. Genel Bilgiler (makinanın amacı ve ana bileşenlerin kısa açıklaması)\n"
        "## 2. Emniyet Kuralları (madde madde, servis öncesi zorunlu adımlar dahil)\n"
        "## 3. Periyodik Bakım (günlük, haftalık, aylık ve yıllık kontrol tablosu)\n\n"
        "Periyodik bakımda yalnızca aşağıdaki parçalara parça numarasıyla atıf yapabilirsin:\n"
        f"{part_lines}\n\nBelge başlığı (#) yazma, doğrudan '## 1.' ile başla.", label="genel bilgiler, emniyet, bakım")

    sections = []
    for batch in chunks(model["error_codes"], 6):
        facts = [{"code": e["code"], "description": e["description"], "severity": e["severity"],
                  "causes": [{"cause": c["cause"], "parts": [f"{p} {parts[p]['name']}" for p in c["parts"]]}
                             for c in e["likely_causes"]]} for e in batch]
        generated = llm.json(
            f"{model['name']} ({model['code']}) servis kılavuzunun hata kodları bölümü için aşağıdaki her hata "
            "kodu adına iki şey yaz:\n"
            "1) symptoms: operatörün veya teknisyenin gözlemleyeceği belirtiler (2-3 cümle)\n"
            "2) steps: olası nedenleri sırayla eleyen kontrol ve giderme adımları (4-7 madde). Adımlarda "
            "yalnızca verilen nedenlere ve parçalara atıf yap.\n\n"
            "Yanıtı şu JSON biçiminde ver: "
            '[{"code": "...", "symptoms": "...", "steps": ["...", "..."]}]\n\n'
            f"Hata kodları:\n{json.dumps(facts, ensure_ascii=False, indent=1)}",
            label=f"hata kodları {batch[0]['code']}..{batch[-1]['code']}")
        by_code = {g["code"]: g for g in generated}

        for e in batch:
            g = by_code.get(e["code"], {"symptoms": e["description"] + ".", "steps": []})
            rows = []
            for c in e["likely_causes"]:
                needed = ", ".join(f"{p} ({parts[p]['name']})" for p in c["parts"])
                rows.append(f"| {c['cause']} | {likelihood(c['weight'])} | "
                            f"{needed or 'Parça gerekmez (ayar, temizlik veya kontrol)'} |")
            causes = "\n".join(rows)
            steps = "\n".join(f"{i}. {s}" for i, s in enumerate(g["steps"], start=1))
            sections.append(
                f"### {e['code']}: {e['description']}\n\n"
                f"**Önem derecesi:** {SEVERITY_TR[e['severity']]}\n\n"
                f"**Belirtiler:** {g['symptoms']}\n\n"
                f"**Olası nedenler**\n\n| Neden | Olasılık | Gerekli parça |\n|---|---|---|\n{causes}\n\n"
                f"**Kontrol ve giderme adımları**\n\n{steps}\n")

    body = (f"# {model['name']} ({model['code']}) Servis Kılavuzu\n\n{intro}\n\n"
            f"## 4. Hata Kodları ve Arıza Giderme\n\n"
            "Olasılık değerleri Anadolu Makina saha servis kayıtlarına dayanır. Kontrol adımlarına en olası "
            "nedenden başlayın.\n\n" + "\n".join(sections))
    meta = {"title": f"{model['name']} Servis Kılavuzu", "doc_type": "manual", "model": model["code"],
            "allowed_roles": ALL_ROLES, "version": "1.0"}
    return meta, body


# ---------------------------------------------------------------- bülten ve politikalar
def bulletin(b: dict, llm: Gemini) -> tuple[dict, str]:
    body = llm.text(
        f"Aşağıdaki konu için bir teknik bülten yaz. Bülten no: {b['id']}, model: {b['model']}, tarih: {b['date']}.\n"
        f"Konu: {b['title']}\nÖzet bilgi: {b['brief']}\n\n"
        "Şu başlıkları kullan: '# {no}: {başlık}', '## Kapsam', '## Sorunun Tanımı', '## Uygulanacak İşlem' "
        "(numaralı adımlar), '## Not'. Özet bilgide olmayan parça numarası veya teknik değer uydurma. "
        "Toplam 200-350 kelime.", label=b["id"])
    meta = {"title": b["title"], "doc_type": "bulletin", "bulletin_no": b["id"], "model": b["model"],
            "date": b["date"], "allowed_roles": b["roles"], "version": "1.0"}
    return meta, body


def warranty_terms(catalog: dict, llm: Gemini) -> tuple[dict, str]:
    durations = ", ".join(f"{m['code']} {m['name']}: {m['warranty_months']} ay" for m in catalog["models"])
    body = llm.text(
        "Anadolu Makina A.Ş. için müşterilere verilen 'Garanti Şartları' belgesini Markdown olarak yaz.\n"
        f"Model bazında garanti süreleri: {durations}. Garanti süresi satış tarihinden başlar.\n"
        "Kapsam dışı durumlar: yanlış kullanım ve operatör hatası, kılavuza aykırı işletme (örneğin önerilmeyen "
        "yağ kullanımı, uygun olmayan kesme parametreleri, aşırı yükte uzun süre çalışma), yetkisiz servis "
        "müdahalesi, sarf malzemeleri (filtreler, yağlar, teflon bant, bıçak, kayış), doğal afet ve elektrik "
        "kaynaklı hasarlar, garanti süresinin dolması.\n"
        "Garanti başvurusu yetkili servis kaydı ile yapılır; karar garanti biriminin incelemesiyle verilir.\n"
        "Başlıklar: '# Garanti Şartları', '## Garanti Süreleri' (tablo), '## Garanti Kapsamı', "
        "'## Kapsam Dışı Durumlar', '## Başvuru ve Değerlendirme Süreci', '## Genel Hükümler'. 400-600 kelime.",
        label="garanti şartları")
    meta = {"title": "Garanti Şartları", "doc_type": "policy", "model": None, "allowed_roles": ALL_ROLES,
            "version": "2.1"}
    return meta, body


def warranty_guide(llm: Gemini) -> tuple[dict, str]:
    body = llm.text(
        "Garanti birimi için iç kullanıma yönelik 'Garanti Değerlendirme Rehberi' yaz. Garanti uzmanının bir "
        "talebi nasıl değerlendireceğini adım adım anlatsın:\n"
        "1) Seri numarasından satış tarihi ve model garanti süresi kontrolü (süre dolduysa ret).\n"
        "2) Servis kaydındaki teşhisin incelenmesi: üretim veya malzeme kaynaklı arızalar onaylanır.\n"
        "3) Kullanım kaynaklı nedenler reddedilir. Örnekler: operatör kullanım hatası, program hatası nedeniyle "
        "eksen sınırının aşılması, acil stop butonunun basılı bırakılması, konveyöre uzun talaş sarması, uygun "
        "olmayan film veya yağ kullanımı, yanlış kesme parametresi, yüksek basınçta uzun süre çalışma.\n"
        "4) Parça değişimi olmayan işlerde garanti içindeyse işçilik garanti kapsamında değerlendirilir.\n"
        "5) Emin olunamayan durumlarda 'İnceleme gerekli' kararı verilir ve parça merkeze istenir.\n"
        "6) Her karar gerekçesiyle sisteme kaydedilir.\n"
        "Başlıklar: '# Garanti Değerlendirme Rehberi (İç Kullanım)', '## Amaç', '## Değerlendirme Adımları', "
        "'## Ret Gerekçeleri', '## Örnek Kararlar' (5 kısa örnek), '## Kayıt Kuralları'. 400-600 kelime.",
        label="garanti rehberi")
    meta = {"title": "Garanti Değerlendirme Rehberi", "doc_type": "internal_guide", "model": None,
            "allowed_roles": WARRANTY_ROLES, "version": "1.3"}
    return meta, body


def ssh_procedures(llm: Gemini) -> tuple[dict, str]:
    body = llm.text(
        "Satış sonrası hizmetler (SSH) birimi için 'Talep Yönetimi Prosedürü' yaz. İçerik:\n"
        "- Talep kategorileri: Arıza, Garanti, Yedek Parça, Şikayet, Diğer (her biri için tanım ve örnek).\n"
        "- Öncelik seviyeleri: Acil (üretim durdu, emniyet riski veya Kritik önem dereceli hata kodu), Yüksek "
        "(Yüksek önem dereceli hata kodu veya müşteri şikayeti), Normal (Orta önem dereceli hata kodu, yedek parça "
        "talebi), Düşük (Düşük önem dereceli hata kodu, bilgi talebi).\n"
        "- Yönlendirme: arıza ve garanti talepleri müşterinin bölgesindeki 'Saha Servis - <Bölge>' ekibine, yedek "
        "parça talepleri 'Yedek Parça' ekibine, şikayetler 'Müşteri İlişkileri' ekibine.\n"
        "- Müdahale süresi hedefleri: Acil 4 saat, Yüksek 1 iş günü, Normal 3 iş günü, Düşük 5 iş günü.\n"
        "- Eskalasyon: hedef süre aşılırsa SSH yöneticisine bildirilir.\n"
        "- Talep metninden seri numarası ve hata kodu çıkarılmalı; seri numarası yoksa müşteriden istenmeli.\n"
        "Başlıklar: '# Talep Yönetimi Prosedürü', '## Amaç ve Kapsam', '## Talep Kategorileri', "
        "'## Öncelik Belirleme' (tablo), '## Yönlendirme Kuralları', '## Müdahale Süreleri ve Eskalasyon', "
        "'## Kayıt Kuralları'. 400-600 kelime.", label="talep prosedürü")
    meta = {"title": "Talep Yönetimi Prosedürü", "doc_type": "procedure", "model": None,
            "allowed_roles": INTERNAL_ROLES, "version": "3.0"}
    return meta, body


# ---------------------------------------------------------------- otomatik kontrol
def _stem(word: str) -> str:
    # Türkçe ekleri kabaca yok saymak için kelimenin ilk 5 harfi
    return word.lower()[:5]


def check_document(path: Path, catalog: dict) -> list[str]:
    """LLM'in yazdığı kısımlardaki olası hataları bulur. Uyarı verir, dosyayı değiştirmez.

    1) Katalogda olmayan parça numarası
    2) Hata kodu bölümünde, o kodun nedenleri arasında olmayan bir parçaya atıf
    3) Tablo satırında parça numarası ile satırdaki metnin uyuşmaması
       (örn. "dönüş filtresi (HP-3015)" yazıp doğrusal cetvelin numarasını vermek)
    """
    import re
    text = path.read_text(encoding="utf-8")
    parts = {p["part_no"]: p for p in catalog["parts"]}
    warnings = []

    for no in sorted(set(re.findall(r"\b[A-Z]{2}-\d{4}\b", text))):
        if no not in parts and not re.match(r"(TB|IT)-\d{4}", no):
            warnings.append(f"katalogda olmayan parça numarası: {no}")

    codes = {e["code"]: e for m in catalog["models"] for e in m["error_codes"]}
    for section in re.split(r"\n### ", text)[1:]:
        code = section.split(":")[0].strip()
        if code in codes and "**Kontrol ve giderme adımları**" in section:
            allowed = {p for c in codes[code]["likely_causes"] for p in c["parts"]}
            steps = section.split("**Kontrol ve giderme adımları**")[1]
            for no in set(re.findall(r"\b[A-Z]{2}-\d{4}\b", steps)) - allowed:
                warnings.append(f"{code} adımlarında ilgisiz parça: {no}")

    for line in text.splitlines():
        if not line.startswith("|") or "Olasılık" in line:
            continue
        nos = re.findall(r"\(([A-Z]{2}-\d{4})\)", line)
        row_stems = {_stem(w) for w in re.findall(r"\w{4,}", line)}
        for no in nos:
            if no in parts:
                name_stems = {_stem(w) for w in re.findall(r"\w{4,}", parts[no]["name"])}
                if not name_stems & row_stems:
                    warnings.append(f"parça adı satırla uyuşmuyor: {no} ({parts[no]['name']}) -> {line.strip()[:90]}")
    return warnings


# ---------------------------------------------------------------- ana akış
def plan(catalog: dict) -> list[tuple[Path, str, callable]]:
    parts = {p["part_no"]: p for p in catalog["parts"]}
    jobs = []
    for m in catalog["models"]:
        jobs.append((DOCS / "manuals" / f"{m['code'].lower()}-servis-kilavuzu.md", m["code"],
                     lambda llm, m=m: manual(m, parts, llm)))
    for b in BULLETINS:
        jobs.append((DOCS / "bulletins" / f"{b['id']}.md", b["model"], lambda llm, b=b: bulletin(b, llm)))
    jobs.append((DOCS / "policies" / "garanti-sartlari.md", "policy", lambda llm: warranty_terms(catalog, llm)))
    jobs.append((DOCS / "internal" / "garanti-degerlendirme-rehberi.md", "policy", warranty_guide))
    jobs.append((DOCS / "procedures" / "talep-yonetimi-proseduru.md", "policy", ssh_procedures))
    return jobs


def main() -> int:
    parser = argparse.ArgumentParser(description="Servis dokümanlarını Gemini ile üretir.")
    parser.add_argument("--force", action="store_true", help="Var olan dosyaları da yeniden üretir.")
    parser.add_argument("--only", help="Yalnızca bu modelin (örn. X-300) dokümanlarını ya da 'policy' üretir.")
    parser.add_argument("--ping", action="store_true", help="Sadece kısa bir test çağrısı yapar (anahtar ve model kontrolü).")
    parser.add_argument("--check", action="store_true", help="Üretmeden, var olan dokümanları otomatik kontrol eder.")
    args = parser.parse_args()

    if args.check:
        catalog = load_catalog()
        total = 0
        for f in sorted(DOCS.rglob("*.md")):
            warnings = check_document(f, catalog)
            total += len(warnings)
            for w in warnings:
                print(f"{f.relative_to(REPO_ROOT)}: {w}")
        print(f"Kontrol bitti: {total} uyarı.")
        return 0

    load_dotenv(REPO_ROOT / ".env")
    api_key, model_name = os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL")
    fallback = os.getenv("GEMINI_FALLBACK_MODEL") or None
    if not api_key or not model_name:
        print("HATA: .env dosyasında GEMINI_API_KEY ve GEMINI_MODEL tanımlı olmalı.")
        return 1

    llm = Gemini(api_key, model_name, fallback)
    if args.ping:
        print(f"Model: {model_name}" + (f" (yedek: {fallback})" if fallback else ""))
        print("Yanıt:", llm.text("Tek kelimeyle cevap ver: Türkiye'nin başkenti neresi?", label="ping"))
        return 0
    catalog = load_catalog()
    jobs = [j for j in plan(catalog) if not args.only or j[1] == args.only]
    started = time.perf_counter()
    for path, _, job in jobs:
        if path.exists() and not args.force:
            print(f"  atlandı (var): {path.relative_to(REPO_ROOT)}")
            continue
        print(f"Üretiliyor: {path.name}")
        meta, body = job(llm)
        meta["generated_by"] = ", ".join(sorted(llm.used_models)) or model_name
        llm.used_models.clear()
        write(path, meta, body)
        for w in check_document(path, catalog):
            print(f"    KONTROL ET: {w}")
    print(f"\nTamamlandı: {llm.calls} Gemini çağrısı, {time.perf_counter() - started:.0f} sn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
