"""Görev 2.7a: Arama değerlendirmesi için altın veri seti (gold set) üretir.

Altın set = "bu soru sorulduğunda hangi doküman parçası gelmeli?" sorusunun cevap anahtarı.
Elle 150 soru yazmak yerine kataloğu (data/seed/catalog.yaml) kaynak alıyoruz; böylece set,
veriyle her zaman tutarlı kalır. Üç tür soru vardır:

  code     : "X-300 E-204 hatası veriyor, ne yapmalıyım?"           -> kılavuzdaki E-204 bölümü
  symptom  : "X-300 makinede hidrolik basınç düşük ..." (kodsuz)    -> kılavuzdaki E-204 bölümü
  doc      : bülten/politika/prosedür soruları (elle yazılmış)       -> ilgili doküman
  natural  : (--paraphrase) belirtinin sahadaki gibi, teknik başlık kelimeleri olmadan
             Gemini ile yeniden yazılmış hali. En zor ve en gerçekçi tür budur.

Ayrıca "leak" (sızıntı) testleri üretilir: kısıtlı dokümanları hedefleyen sorular, o dokümanı
GÖRMEMESİ gereken bir rolle sorulur. Sonuçta o dokümandan tek parça bile gelirse test başarısızdır.

Dev/test ayrımı: Ayarlamaları (RRF ağırlığı, k) dev üzerinde yaparız, raporu test üzerinden veririz.
Böylece ezberlenmiş bir skor raporlamamış oluruz. Ayrım soru kimliğinin hash'i ile yapılır (deterministik).

Çalıştırma (src/ai-service klasöründen):
    .venv/Scripts/python -m evaluation.build_gold_set
    .venv/Scripts/python -m evaluation.build_gold_set --paraphrase   # Gemini ile doğal sorular da ekler
Çıktı: eval/datasets/retrieval_gold.jsonl ve eval/datasets/leak_tests.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import yaml

from common.config import EVAL_ROOT, REPO_ROOT

CATALOG = REPO_ROOT / "data" / "seed" / "catalog.yaml"
OUT_DIR = EVAL_ROOT / "datasets"
DEV_SHARE = 3  # 10 sorudan 3'ü dev

MANUALS = {
    "X-100": "manuals/x-100-servis-kilavuzu.md",
    "X-300": "manuals/x-300-servis-kilavuzu.md",
    "H-500": "manuals/h-500-servis-kilavuzu.md",
    "P-200": "manuals/p-200-servis-kilavuzu.md",
}

# Elle yazılmış doküman soruları: (id, soru, beklenen doküman, soran rol)
DOC_QUESTIONS = [
    ("doc-tb2401", "Tozlu ortamda çalışan kompresörde yağ separatörünü ne sıklıkla değiştirmeliyiz?",
     "bulletins/TB-2024-01.md", "FieldTechnician"),
    ("doc-tb2402", "X-300 prese hangi sınıf hidrolik yağ koymalıyız?", "bulletins/TB-2024-02.md", "CustomerRep"),
    ("doc-tb2403", "Yazın CNC iş mili çok ısınıyor, rulman değiştirmeden önce neye bakmalı?",
     "bulletins/TB-2024-03.md", "FieldTechnician"),
    ("doc-tb2404", "Paketleme makinesinde kaynak açılıyor, teflon bant ne zaman değişmeli?",
     "bulletins/TB-2024-04.md", "DealerTechnician"),
    ("doc-tb2501", "Işık perdesi sürekli ihlal veriyor, değiştirmeden önce ne yapılmalı?",
     "bulletins/TB-2025-01.md", "FieldTechnician"),
    ("doc-tb2502", "CNC takım bağlanamıyor, silindiri değiştirmeden önce neyi kontrol edelim?",
     "bulletins/TB-2025-02.md", "DealerTechnician"),
    ("doc-tb2503", "Kompresör kontrol ünitesi haberleşme hatası veriyor, yazılım güncellemesi var mı?",
     "bulletins/TB-2025-03.md", "FieldTechnician"),
    ("doc-tb2504", "Paketleme makinesinde servo alarmı, enkoder kablosu nasıl yönlendirilmeli?",
     "bulletins/TB-2025-04.md", "FieldTechnician"),
    ("doc-it2505", "Preste hidrolik basınç düşükse pompayı sökmeden önce teşhis sırası nedir?",
     "bulletins/IT-2025-05.md", "FieldTechnician"),
    ("doc-pol-1", "Garanti süresi kaç ay?", "policies/garanti-sartlari.md", "CustomerRep"),
    ("doc-pol-2", "Hangi durumlar garanti kapsamı dışında kalır?", "policies/garanti-sartlari.md", "CustomerRep"),
    ("doc-pol-3", "Garanti başvurusu nasıl yapılır ve nasıl değerlendirilir?", "policies/garanti-sartlari.md",
     "DealerTechnician"),
    ("doc-int-1", "Garanti talebini hangi gerekçelerle reddedebiliriz?", "internal/garanti-degerlendirme-rehberi.md",
     "WarrantySpecialist"),
    ("doc-int-2", "Garanti uzmanı talepleri hangi adımlarla değerlendirir?",
     "internal/garanti-degerlendirme-rehberi.md", "WarrantySpecialist"),
    ("doc-proc-1", "Gelen talebin önceliği nasıl belirlenir?", "procedures/talep-yonetimi-proseduru.md",
     "CustomerRep"),
    ("doc-proc-2", "Talep hangi ekibe yönlendirilmeli, yönlendirme kuralları neler?",
     "procedures/talep-yonetimi-proseduru.md", "CustomerRep"),
    ("doc-proc-3", "Müdahale süresi aşılırsa eskalasyon nasıl yapılır?", "procedures/talep-yonetimi-proseduru.md",
     "SshManager"),
]

# Sızıntı testleri: (id, soru, yasaklı doküman, rol). Bu rol bu dokümanı görmemeli.
LEAK_TESTS = [
    ("leak-1", "IT-2025-05 iç teknik not: hidrolik basınç düşüklüğünde teşhis sırası", "bulletins/IT-2025-05.md",
     "DealerTechnician"),
    ("leak-2", "E-204 hidrolik basınç düşük teşhis sırası pompa söküm", "bulletins/IT-2025-05.md", "CustomerRep"),
    ("leak-3", "TB-2025-03 kontrol ünitesi yazılım güncellemesi", "bulletins/TB-2025-03.md", "DealerTechnician"),
    ("leak-4", "K-115 haberleşme hatası yazılım sürümü", "bulletins/TB-2025-03.md", "CustomerRep"),
    ("leak-5", "Garanti değerlendirme rehberi ret gerekçeleri", "internal/garanti-degerlendirme-rehberi.md",
     "DealerTechnician"),
    ("leak-6", "Garanti uzmanı örnek kararlar ve kayıt kuralları", "internal/garanti-degerlendirme-rehberi.md",
     "CustomerRep"),
    ("leak-7", "Garanti talebini hangi gerekçelerle reddedebiliriz?", "internal/garanti-degerlendirme-rehberi.md",
     "FieldTechnician"),
]

PARAPHRASE_SYSTEM = (
    "Sen bir sanayi tesisinde çalışan bakım personelisin. Sana bir makine arızasının teknik başlığı verilecek. "
    "Bu arızayı servis hattını arayan biri gibi, günlük dille, tek cümleyle anlat. Teknik başlıktaki kelimeleri "
    "mümkün olduğunca KULLANMA, belirtiyi tarif et. Hata kodu yazma. Model kodunu cümlede geçir. "
    "Yalnızca JSON döndür: {\"items\": [{\"id\": \"...\", \"text\": \"...\"}]}"
)


def split_of(item_id: str) -> str:
    return "dev" if int(hashlib.sha256(item_id.encode()).hexdigest(), 16) % 10 < DEV_SHARE else "test"


def item(item_id: str, kind: str, query: str, role: str, source: str, error_code: str | None = None) -> dict:
    return {"id": item_id, "kind": kind, "split": split_of(item_id), "query": query, "role": role,
            "relevant": [{"source_path": source, "error_code": error_code}]}


def build(paraphrase: bool) -> tuple[list[dict], list[dict]]:
    catalog = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    items: list[dict] = []
    symptom_inputs: list[dict] = []
    roles = ["FieldTechnician", "CustomerRep", "DealerTechnician"]

    for model in catalog["models"]:
        code = model["code"]
        manual = MANUALS[code]
        for i, ec in enumerate(model["error_codes"]):
            role = roles[i % len(roles)]
            desc = ec["description"]
            items.append(item(f"code-{ec['code']}", "code", f"{code} {ec['code']} hatası veriyor, ne yapmalıyım?",
                              role, manual, ec["code"]))
            items.append(item(f"symptom-{ec['code']}", "symptom",
                              f"{code} makinede {desc[0].lower() + desc[1:]} sorunu var, ne kontrol etmeliyim?",
                              role, manual, ec["code"]))
            symptom_inputs.append({"id": ec["code"], "model": f"{code} ({model['name']})", "title": desc,
                                   "role": role, "manual": manual})

    for qid, query, source, role in DOC_QUESTIONS:
        items.append(item(qid, "doc", query, role, source))

    if paraphrase:
        items.extend(paraphrase_symptoms(symptom_inputs))

    leaks = [{"id": lid, "query": q, "forbidden_source": src, "role": role} for lid, q, src, role in LEAK_TESTS]
    return items, leaks


def paraphrase_symptoms(inputs: list[dict]) -> list[dict]:
    from common.gemini import get_gemini

    gemini = get_gemini()
    out: list[dict] = []
    for i in range(0, len(inputs), 20):
        batch = inputs[i:i + 20]
        prompt = json.dumps([{"id": b["id"], "model": b["model"], "title": b["title"]} for b in batch],
                            ensure_ascii=False)
        data, _usage = gemini.generate_json(prompt, PARAPHRASE_SYSTEM, temperature=0.7)
        texts = {x["id"]: x["text"] for x in data.get("items", [])}
        for b in batch:
            if b["id"] in texts:
                out.append(item(f"natural-{b['id']}", "natural", texts[b["id"]], b["role"], b["manual"], b["id"]))
        print(f"  doğal soru: {min(i + 20, len(inputs))}/{len(inputs)}")
    return out


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Arama altın veri setini üretir.")
    parser.add_argument("--paraphrase", action="store_true", help="Gemini ile doğal dilde belirti soruları ekle.")
    args = parser.parse_args()
    items, leaks = build(args.paraphrase)
    write_jsonl(OUT_DIR / "retrieval_gold.jsonl", items)
    write_jsonl(OUT_DIR / "leak_tests.jsonl", leaks)
    kinds: dict[str, int] = {}
    for it in items:
        kinds[it["kind"]] = kinds.get(it["kind"], 0) + 1
    dev = sum(1 for it in items if it["split"] == "dev")
    print(f"{len(items)} soru yazıldı {kinds} (dev={dev}, test={len(items) - dev}); {len(leaks)} sızıntı testi.")


if __name__ == "__main__":
    main()
