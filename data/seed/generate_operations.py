"""Adım 1.5c: Operasyon verisi üretimi.

Ana veriyi (generate_master) kullanarak talepleri, servis kayıtlarını, değişen
parçaları ve garanti taleplerini üretir. Arızalar katalogdaki likely_causes
olasılıklarına göre seçilir; üstüne iki desen eklenir:

  1. Mevsimsel desen: yaz aylarında aşırı ısınma hataları artar.
  2. Gizli trend: TREND_BATCH partisindeki X-300'lerde TREND_START'tan itibaren
     hidrolik pompa contası arızası belirgin şekilde artar.

Her kaydın yanında "_truth" ile başlayan doğru cevap alanları da üretilir
(doğru kategori, doğru neden, doğru seri no...). Bunlar veritabanına yazılmaz;
Faz 2 ve 4'teki değerlendirme setlerinin kaynağıdır.

Önizleme (repo kökünden):
    src/ai-service/.venv/Scripts/python data/seed/generate_operations.py
"""
from __future__ import annotations

import json
import random
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path

import seed_config as cfg
from generate_master import generate as generate_master, load_catalog

HERE = Path(__file__).parent

SEVERITY_TO_PRIORITY = {"Low": "Low", "Medium": "Normal", "High": "High", "Critical": "Urgent"}
# Hata kodunun seçilme ağırlığı: hafif arızalar daha sık görülür
SEVERITY_FREQUENCY = {"Low": 1.3, "Medium": 1.2, "High": 0.9, "Critical": 0.4}
# Garanti reddine yol açan nedenler (yanlış kullanım, operatör hatası vb.)
WARRANTY_EXCLUSION_HINTS = ("kullanım hatası", "Program hatası", "basılı bırakılmış", "uzun talaş",
                            "Film kalitesi", "Yanlış kesme parametresi", "uzun çalışma")

CUSTOMER_TEMPLATES = [
    "Merhaba, {model} makinamızda {symptom}. Ekranda {code} hatası görünüyor. Seri no: {serial}. Teknik servis rica ediyoruz.",
    "{model} {symptom_lower}, {code} hatası veriyor. Üretim durdu, acil destek lazım.",
    "makina {code} hatası veriyor {symptom_lower} acil bakılması lazım",
    "Merhaba, {serial} seri numaralı {model} cihazımızda {symptom_lower} sorunu yaşıyoruz. Servis talep ediyoruz.",
    "Bugün sabahtan beri {model}'de {symptom_lower}. Hata kodu {code}. Yardımcı olur musunuz?",
    "{code} alarmı çıktı. {symptom}. Makina seri no {serial}",
    "Sayın yetkili, firmamızdaki {model} ({serial}) için arıza kaydı açmak istiyoruz: {symptom_lower}.",
    "makinada sorun var {symptom_lower} ekranda {code} yazıyo",
]
WARRANTY_SUFFIXES = [" Makina garanti kapsamında, ücretlendirme olmaması gerekiyor.",
                     " Garanti süremiz devam ediyor, bilginize.",
                     " Cihaz garantili, garanti kapsamında değerlendirilmesini rica ederiz."]
SPARE_PART_TEMPLATES = [
    "{model} için {part} fiyat ve stok bilgisi alabilir miyiz? Seri no {serial}.",
    "{part} siparişi vermek istiyoruz, {model} makinamız için. 2 adet lazım.",
    "Yedek parça talebi: {part} ({part_no}). Ne zaman temin edilir?",
]
COMPLAINT_TEMPLATES = [
    "Geçen hafta servis gelmesi gerekiyordu ama kimse gelmedi. Çok mağdur olduk, dönüş bekliyoruz.",
    "Teknisyen arızayı giderdi ama 3 gün sonra aynı sorun tekrar başladı. Bu kabul edilemez.",
    "Servis ücreti beklediğimizden çok yüksek çıktı, fatura detayını istiyoruz.",
    "Çağrı merkezine ulaşamıyoruz, 2 gündür dönüş yapılmadı.",
]


# ---------------------------------------------------------------- yardımcılar
def work_datetime(rng: random.Random, d: date) -> datetime:
    """Çoğunlukla mesai saatlerinde, bazen akşam saatlerinde bir zaman üretir."""
    hour = rng.choices([rng.randint(8, 17), rng.randint(18, 22)], [0.85, 0.15])[0]
    return datetime.combine(d, time(hour, rng.randint(0, 59)))


def months_between(start: date, end: date):
    d = date(start.year, start.month, 1)
    while d <= end:
        yield d
        d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)


def noisy_code(rng: random.Random, code: str) -> str | None:
    """Teknisyenin yazdığı hata kodu: çoğunlukla doğru, bazen eksik ya da hatalı."""
    r = rng.random()
    if r < 0.88:
        return code
    if r < 0.95:
        return None
    return rng.choice([code.replace("-", ""), code.lower(), code[:-1]])


# ---------------------------------------------------------------- olay üretimi
def build_incidents(rng: random.Random, master: dict, catalog: dict) -> list[dict]:
    """Her makina için ay ay arıza olaylarını üretir (henüz talep değil, ham olay)."""
    model_by_id = {m["id"]: m for m in master["models"]}
    catalog_models = {m["code"]: m for m in catalog["models"]}
    incidents = []

    for machine in master["machines"]:
        if machine["installed_at"] is None:
            continue
        installed = date.fromisoformat(machine["installed_at"])
        model_code = model_by_id[machine["model_id"]]["code"]
        codes = catalog_models[model_code]["error_codes"]
        rate = cfg.MONTHLY_FAILURE_RATE[model_code]
        in_trend = model_code == cfg.TREND_MODEL and machine["production_batch"] == cfg.TREND_BATCH

        for month in months_between(installed, cfg.DATA_END):
            last_day = (date(month.year + (month.month == 12), month.month % 12 + 1, 1) - timedelta(days=1))
            first_day = max(month, installed)
            last_day = min(last_day, cfg.DATA_END)

            def pick_day():
                return first_day + timedelta(days=rng.randint(0, (last_day - first_day).days))

            # Normal arızalar
            if rng.random() < rate:
                weights = [SEVERITY_FREQUENCY[e["severity"]] *
                           (cfg.SUMMER_MULTIPLIER if month.month in cfg.SUMMER_MONTHS and e["code"] in cfg.SUMMER_CODES else 1.0)
                           for e in codes]
                err = rng.choices(codes, weights)[0]
                cause = rng.choices(err["likely_causes"], [c["weight"] for c in err["likely_causes"]])[0]
                incidents.append({"machine": machine, "model_code": model_code, "error": err,
                                  "cause": cause, "date": pick_day(), "trend": False})

            # Gizli trend: ek pompa contası arızaları
            if in_trend and month >= cfg.TREND_START and rng.random() < cfg.TREND_EXTRA_MONTHLY_RATE:
                err = next(e for e in codes if e["code"] == cfg.TREND_CODE)
                cause = next(c for c in err["likely_causes"] if c["cause"] == cfg.TREND_CAUSE)
                incidents.append({"machine": machine, "model_code": model_code, "error": err,
                                  "cause": cause, "date": pick_day(), "trend": True})

    incidents.sort(key=lambda i: i["date"])
    return incidents


# ---------------------------------------------------------------- talepler ve kayıtlar
def generate() -> dict:
    rng = random.Random(cfg.SEED + 1)
    master = generate_master()
    catalog = load_catalog()

    model_by_id = {m["id"]: m for m in master["models"]}
    customers = {c["id"]: c for c in master["customers"]}
    dealers = {d["id"]: d for d in master["dealers"]}
    parts = {p["part_no"]: p for p in master["parts"]}
    field_techs = [u for u in master["users"] if u["role"] == "FieldTechnician"]
    dealer_techs: dict[int, list[dict]] = {}
    for u in master["users"]:
        if u["role"] == "DealerTechnician":
            dealer_techs.setdefault(u["dealer_id"], []).append(u)
    warranty_specialists = [u for u in master["users"] if u["role"] == "WarrantySpecialist"]

    tickets, records, record_parts, claims = [], [], [], []
    unclassified_from = cfg.DATA_END - timedelta(days=cfg.UNCLASSIFIED_LAST_DAYS)
    open_from = cfg.DATA_END - timedelta(days=cfg.OPEN_RECORD_LAST_DAYS)
    pending_from = cfg.DATA_END - timedelta(days=cfg.PENDING_WARRANTY_LAST_DAYS)

    def add_ticket(created: datetime, customer_id: int, raw_text: str, category: str, priority: str,
                   serial: str | None, team: str | None, truth: dict) -> dict:
        unclassified = created.date() >= unclassified_from
        t = {
            "id": len(tickets) + 1,
            "channel": rng.choices(["Email", "WebForm", "Phone", "Dealer"], [0.35, 0.25, 0.25, 0.15])[0],
            "customer_id": customer_id,
            # Yeni talepte seri no henüz çıkarılmadı (AI'ın işi); eski taleplerde biliniyor.
            "serial_no": None if unclassified else serial,
            "raw_text": raw_text,
            "category": None if unclassified else category,
            "priority": None if unclassified else priority,
            "assigned_team": None if unclassified else team,
            "status": "New" if unclassified else "Closed",
            "created_at": created.isoformat(),
            "_truth": {"category": category, "priority": priority, "serial_no": serial, **truth},
        }
        tickets.append(t)
        return t

    # 1) Arızaya bağlı talepler, servis kayıtları ve garanti talepleri
    for inc in build_incidents(rng, master, catalog):
        machine, err, cause = inc["machine"], inc["error"], inc["cause"]
        customer = customers[machine["customer_id"]]
        dealer = dealers[customer["dealer_id"]]
        model = model_by_id[machine["model_id"]]
        sold = date.fromisoformat(machine["sold_at"])
        warranty_end = sold + timedelta(days=round(model["warranty_months"] * 30.44))
        under_warranty = inc["date"] <= warranty_end

        symptom = err["description"]
        text = rng.choice(CUSTOMER_TEMPLATES).format(
            model=model["code"], symptom=symptom, symptom_lower=symptom.lower(),
            code=err["code"], serial=machine["serial_no"])
        category = "Malfunction"
        # Garanti içindeki müşterilerin bir kısmı garanti talep eder; süresi dolmuş bazı müşteriler de
        # garanti talep eder (bu talepler süre aşımından reddedilmeli).
        if (under_warranty and rng.random() < 0.35) or (not under_warranty and rng.random() < 0.06):
            text += rng.choice(WARRANTY_SUFFIXES)
            category = "Warranty"
        created = work_datetime(rng, inc["date"])
        team = f"Saha Servis - {dealer['region']}"
        ticket = add_ticket(created, customer["id"], text, category, SEVERITY_TO_PRIORITY[err["severity"]],
                            machine["serial_no"], team,
                            {"error_code": err["code"], "cause": cause["cause"], "trend": inc["trend"],
                             "serial_in_text": machine["serial_no"] in text})

        # Servis kaydı: bayi teknisyeni ya da merkez saha teknisyeni
        tech = rng.choice(dealer_techs[dealer["id"]]) if rng.random() < 0.4 else rng.choice(field_techs)
        rec_created = work_datetime(rng, created.date() + timedelta(days=rng.randint(0, 3)))
        if rec_created < created:
            rec_created = created + timedelta(hours=rng.randint(1, 4))
        is_open = rec_created.date() >= open_from
        # Nadir nedenler daha sık yanlış teşhis edilir: ilk seferde çözüm olasılığı nedenin sıklığıyla artar
        first_time_fix = rng.random() < 0.6 + 0.35 * cause["weight"]
        if cause["parts"]:
            action = ", ".join(parts[p]["name"] for p in cause["parts"]) + " değiştirildi. Test çalıştırması yapıldı."
            duration = rng.randint(60, 300)
        else:
            action = "Parça değişimi gerekmedi. Kontrol, temizlik ve ayar yapıldı, test çalıştırması yapıldı."
            duration = rng.randint(30, 150)
        record = {
            "id": len(records) + 1,
            "ticket_id": ticket["id"],
            "serial_no": machine["serial_no"],
            "technician_id": tech["id"],
            "symptom": f"{symptom}. Müşteri {err['code']} alarmı bildirdi.",
            "error_code": noisy_code(rng, err["code"]),
            "diagnosis": None if is_open else cause["cause"],
            "action_taken": None if is_open else action,
            "duration_min": None if is_open else duration,
            "first_time_fix": None if is_open else first_time_fix,
            "created_at": rec_created.isoformat(),
            "closed_at": None if is_open else (rec_created + timedelta(hours=rng.randint(1, 96))).isoformat(),
            "_truth": {"error_code": err["code"], "cause": cause["cause"], "trend": inc["trend"]},
        }
        records.append(record)
        if is_open:
            ticket["status"] = "InProgress" if ticket["status"] != "New" else "New"
            continue

        for p in cause["parts"]:
            qty = rng.randint(1, 2) if p.startswith("GN-900") and "yağ" in parts[p]["name"].lower() else 1
            record_parts.append({"service_record_id": record["id"], "part_no": p, "qty": qty})

        # Garanti talebi: garanti içinde parça değişen kayıtlar ve müşterinin garanti istediği kayıtlar için
        if (under_warranty and cause["parts"]) or category == "Warranty":
            excluded = any(h.lower() in cause["cause"].lower() for h in WARRANTY_EXCLUSION_HINTS)
            if not under_warranty:
                truth_decision, reason = "Rejected", "Garanti süresi dolmuş"
            elif excluded:
                truth_decision, reason = "Rejected", "Garanti kapsamı dışı neden (kullanım veya işletme kaynaklı)"
            elif not cause["parts"]:
                truth_decision, reason = "Approved", "Garanti içinde, parça değişimi yok (işçilik)"
            else:
                truth_decision, reason = "Approved", "Garanti içinde, üretim veya malzeme kaynaklı arıza"
            pending = rec_created.date() >= pending_from
            decided_at = rec_created + timedelta(days=rng.randint(1, 5))
            claims.append({
                "id": len(claims) + 1,
                "serial_no": machine["serial_no"],
                "service_record_id": record["id"],
                "ai_suggestion": None,       # Sistem geçmişte yoktu; AI önerileri ileride üretilecek
                "ai_reasoning": None,
                "decision": None if pending else truth_decision,
                "decided_by_id": None if pending else rng.choice(warranty_specialists)["id"],
                "decided_at": None if pending else decided_at.isoformat(),
                "created_at": rec_created.isoformat(),
                "_truth": {"decision": truth_decision, "reason": reason, "warranty_end": warranty_end.isoformat()},
            })

    # 2) Arızaya bağlı olmayan talepler: yedek parça ve şikayet
    n_fault = len(tickets)
    machines = master["machines"]
    for share, kind in ((cfg.SPARE_PART_TICKET_SHARE, "SparePart"), (cfg.COMPLAINT_TICKET_SHARE, "Complaint")):
        for _ in range(round(n_fault * share)):
            machine = rng.choice([m for m in machines if m["installed_at"]])
            model = model_by_id[machine["model_id"]]
            customer = customers[machine["customer_id"]]
            start = date.fromisoformat(machine["installed_at"])
            if start >= cfg.DATA_END:
                continue
            day = start + timedelta(days=rng.randint(0, (cfg.DATA_END - start).days))
            if kind == "SparePart":
                compatible = [c["part_no"] for c in master["part_compatibility"] if c["model_id"] == model["id"]]
                p = parts[rng.choice(compatible)]
                text = rng.choice(SPARE_PART_TEMPLATES).format(model=model["code"], part=p["name"],
                                                               part_no=p["part_no"], serial=machine["serial_no"])
                team, priority = "Yedek Parça", "Normal"
            else:
                text = rng.choice(COMPLAINT_TEMPLATES)
                team, priority = "Müşteri İlişkileri", "High"
            t = add_ticket(work_datetime(rng, day), customer["id"], text, kind, priority,
                           machine["serial_no"] if machine["serial_no"] in text else None, team,
                           {"serial_in_text": machine["serial_no"] in text})
            if t["status"] != "New":
                t["status"] = "Resolved" if kind == "Complaint" and rng.random() < 0.2 else "Closed"

    tickets.sort(key=lambda t: t["created_at"])
    # Talepler tarih sırasına göre yeniden numaralanır; kayıtlardaki referanslar da güncellenir
    id_map = {t["id"]: i for i, t in enumerate(tickets, start=1)}
    for t in tickets:
        t["id"] = id_map[t["id"]]
    for r in records:
        r["ticket_id"] = id_map[r["ticket_id"]]

    return {**master, "tickets": tickets, "service_records": records,
            "service_record_parts": record_parts, "warranty_claims": claims}


def print_stats(data: dict) -> None:
    for name in ("tickets", "service_records", "service_record_parts", "warranty_claims"):
        print(f"{name:22s} {len(data[name]):6d}")
    t = data["tickets"]
    print("\nTalep durumu:", dict(Counter(x["status"] for x in t)))
    print("Kategori (doğru):", dict(Counter(x["_truth"]["category"] for x in t)))
    w = data["warranty_claims"]
    print("Garanti kararı:", dict(Counter(x["decision"] for x in w)))

    # Gizli trend kontrolü: trend partisindeki X-300'lerde aylık E-204 sayısı
    batch_serials = {m["serial_no"] for m in data["machines"] if m["production_batch"] == cfg.TREND_BATCH}
    monthly = Counter(r["created_at"][:7] for r in data["service_records"]
                      if r["serial_no"] in batch_serials and r["_truth"]["error_code"] == cfg.TREND_CODE)
    print(f"\n{cfg.TREND_BATCH} partisinde aylık {cfg.TREND_CODE} servis kaydı (2026):")
    print("  " + "  ".join(f"{m[5:]}:{monthly.get(m, 0)}" for m in [f"2026-{i:02d}" for i in range(1, 11)]))


if __name__ == "__main__":
    data = generate()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name in ("tickets", "service_records", "service_record_parts", "warranty_claims"):
        (out / f"{name}.json").write_text(json.dumps(data[name], ensure_ascii=False, indent=2), encoding="utf-8")
    print_stats(data)
