"""Adım 1.5b: Ana veri üretimi.

Katalogdan modelleri, hata kodlarını ve parçaları okur; bayileri, müşterileri,
kullanıcıları ve makinaları üretir. Veritabanına yazmaz (o iş Adım 1.5d'de):
yalnızca Python veri yapıları döndürür.

Önizleme için (repo kökünden):
    src/ai-service/.venv/Scripts/python data/seed/generate_master.py
Çıktılar data/seed/out/ klasörüne JSON olarak yazılır (git'e girmez).
"""
from __future__ import annotations

import json
import random
import uuid
from datetime import date, timedelta
from pathlib import Path

import yaml
from faker import Faker

import seed_config as cfg

HERE = Path(__file__).parent
# Kullanıcı Id'leri bu namespace'ten türetilir: aynı kullanıcı adı her seferinde aynı GUID'i alır.
# Keycloak'a kullanıcıları aktarırken de aynı Id'leri kullanacağız (Görev 1.7).
USER_NAMESPACE = uuid.UUID("6f1c2a9e-3b7d-4e2a-9c51-1a2b3c4d5e6f")

TR_ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
SECTORS = ["Metal", "Plastik", "Makina", "Otomotiv Yan Sanayi", "Gıda", "Ambalaj",
           "Mobilya", "Kalıp", "Döküm", "Tekstil", "Elektrik", "Kimya"]
COMPANY_SUFFIXES = ["San. ve Tic. A.Ş.", "San. ve Tic. Ltd. Şti.", "A.Ş.", "Ltd. Şti."]
DEPARTMENTS = {
    "CustomerRep": "Müşteri Hizmetleri",
    "FieldTechnician": "Saha Servis",
    "WarrantySpecialist": "Garanti",
    "SshManager": "Satış Sonrası Hizmetler",
    "SystemAdmin": "Bilgi Teknolojileri",
}
# Demo hesapları: sabit, tahmin edilebilir kullanıcı adlarıyla (demo ve testler için)
DEMO_USERS = {
    "CustomerRep": "demo.temsilci",
    "FieldTechnician": "demo.teknisyen",
    "WarrantySpecialist": "demo.garanti",
    "SshManager": "demo.yonetici",
    "SystemAdmin": "demo.admin",
    "DealerTechnician": "demo.bayi",
}


def load_catalog() -> dict:
    return yaml.safe_load((HERE / "catalog.yaml").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- yardımcılar
def vkn(rng: random.Random) -> str:
    """Kontrol basamağı geçerli 10 haneli vergi kimlik numarası üretir."""
    digits = [rng.randint(0, 9) for _ in range(9)]
    digits[0] = rng.randint(1, 9)
    total = 0
    for i, d in enumerate(digits):
        tmp = (d + 9 - i) % 10
        v = (tmp * 2 ** (9 - i)) % 9
        if tmp != 0 and v == 0:
            v = 9
        total += v
    check = (10 - total % 10) % 10
    return "".join(map(str, digits)) + str(check)


def phone(rng: random.Random) -> str:
    return f"05{rng.randint(30, 59)} {rng.randint(100, 999)} {rng.randint(10, 99)} {rng.randint(10, 99)}"


def slug(text: str) -> str:
    return "".join(ch for ch in text.translate(TR_ASCII).lower() if ch.isalnum())


def random_date(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


# ---------------------------------------------------------------- üreticiler
def build_reference_data(catalog: dict) -> dict:
    """Katalogdan modelleri, hata kodlarını, parçaları ve uyumluluk tablosunu çıkarır."""
    models = [
        {"id": i, "code": m["code"], "name": m["name"], "category": m["category"],
         "warranty_months": m["warranty_months"]}
        for i, m in enumerate(catalog["models"], start=1)
    ]
    model_id = {m["code"]: m["id"] for m in models}
    error_codes = [
        {"model_id": model_id[m["code"]], "code": e["code"],
         "description": e["description"], "severity": e["severity"]}
        for m in catalog["models"] for e in m["error_codes"]
    ]
    stock_rng = random.Random(cfg.SEED + 7)
    parts = [{"part_no": p["part_no"], "name": p["name"], "price": p["price"],
              "stock_qty": 0 if stock_rng.random() < 0.08 else stock_rng.randint(1, 60)}
             for p in catalog["parts"]]
    compatibility = [{"part_no": p["part_no"], "model_id": model_id[m]}
                     for p in catalog["parts"] for m in p["compatible_models"]]
    return {"models": models, "error_codes": error_codes, "parts": parts,
            "part_compatibility": compatibility}


def build_dealers(fake: Faker) -> list[dict]:
    dealers, i = [], 1
    for region, count in cfg.DEALERS_PER_REGION.items():
        for city in cfg.REGIONS[region][:count] if count <= len(cfg.REGIONS[region]) else cfg.REGIONS[region]:
            dealers.append({"id": i, "name": f"{city} {fake.last_name()} Makina Servis", "region": region})
            i += 1
    assert len(dealers) == cfg.DEALER_COUNT, "DEALERS_PER_REGION toplamı DEALER_COUNT ile aynı olmalı"
    return dealers


def build_customers(rng: random.Random, fake: Faker, dealers: list[dict]) -> list[dict]:
    customers, tax_numbers = [], set()
    for i in range(1, cfg.CUSTOMER_COUNT + 1):
        dealer = rng.choice(dealers)
        surname = fake.last_name()
        sector = rng.choice(SECTORS)
        title = f"{surname} {sector} {rng.choice(COMPANY_SUFFIXES)}"
        tax_no = vkn(rng)
        while tax_no in tax_numbers:
            tax_no = vkn(rng)
        tax_numbers.add(tax_no)
        has_contact = rng.random() > 0.05  # %5'inde iletişim bilgisi eksik: gerçek veri temiz gelmez
        customers.append({
            "id": i,
            "title": title,
            "tax_no": tax_no,
            "city": rng.choice(cfg.REGIONS[dealer["region"]]),
            "phone_number": phone(rng) if has_contact else None,
            "email": f"satinalma@{slug(surname)}{slug(sector)[:6]}.com.tr" if has_contact else None,
            "dealer_id": dealer["id"],
        })
    return customers


def build_users(rng: random.Random, fake: Faker, dealers: list[dict]) -> list[dict]:
    users, usernames = [], set()

    def add(role: str, dealer_id: int | None, department: str | None, username: str | None = None):
        full_name = f"{fake.first_name()} {fake.last_name()}"
        if username is None:
            base = slug(full_name.split()[0]) + "." + slug(full_name.split()[-1])
            username, n = base, 2
            while username in usernames:
                username, n = f"{base}{n}", n + 1
        usernames.add(username)
        users.append({
            "id": str(uuid.uuid5(USER_NAMESPACE, username)),
            "username": username,
            "full_name": full_name,
            "role": role,
            "dealer_id": dealer_id,
            "department": department,
        })

    for role, count in cfg.INTERNAL_USERS.items():
        add(role, None, DEPARTMENTS[role], DEMO_USERS[role])          # her rolün ilk kullanıcısı demo hesabı
        for _ in range(count - 1):
            add(role, None, DEPARTMENTS[role])

    for dealer in dealers:
        for k in range(cfg.DEALER_TECHNICIANS_PER_DEALER):
            demo = DEMO_USERS["DealerTechnician"] if dealer["id"] == 1 and k == 0 else None
            add("DealerTechnician", dealer["id"], None, demo)
    return users


def build_machines(rng: random.Random, models: list[dict], customers: list[dict]) -> list[dict]:
    model_by_code = {m["code"]: m for m in models}
    codes = list(cfg.MODEL_SHARE)
    weights = list(cfg.MODEL_SHARE.values())
    sequence = {}  # (model, yıl) -> sıra numarası
    machines = []

    def make(model_code: str, sold_at: date, batch: str | None = None):
        produced = sold_at - timedelta(days=rng.randint(15, 90))
        batch = batch or f"P-{produced.year}-{produced.month:02d}"
        key = (model_code, produced.year)
        sequence[key] = sequence.get(key, 0) + 1
        serial = f"{model_code.replace('-', '')}-{produced.year}-{sequence[key]:06d}"
        # Son 2 ayda satılanların bir kısmı henüz kurulmamış
        not_installed = (cfg.SALES_END - sold_at).days < 60 and rng.random() < 0.4
        installed_at = None if not_installed else sold_at + timedelta(days=rng.randint(3, 30))
        machines.append({
            "serial_no": serial,
            "model_id": model_by_code[model_code]["id"],
            "customer_id": rng.choice(customers)["id"],
            "sold_at": sold_at.isoformat(),
            "installed_at": installed_at.isoformat() if installed_at else None,
            "production_batch": batch,
        })

    # Önce trend partisini garanti altına al: bu partiden yeterli sayıda X-300 sahada olsun.
    year, month = map(int, cfg.TREND_BATCH.split("-")[1:])
    batch_start = date(year, month, 1)
    for _ in range(cfg.TREND_BATCH_MIN_MACHINES):
        sold = batch_start + timedelta(days=rng.randint(20, 120))
        make(cfg.TREND_MODEL, sold, cfg.TREND_BATCH)

    for _ in range(cfg.MACHINE_COUNT - cfg.TREND_BATCH_MIN_MACHINES):
        make(rng.choices(codes, weights)[0], random_date(rng, cfg.SALES_START, cfg.SALES_END))

    machines.sort(key=lambda m: m["sold_at"])
    return machines


def generate() -> dict:
    rng = random.Random(cfg.SEED)
    fake = Faker("tr_TR")
    fake.seed_instance(cfg.SEED)

    data = build_reference_data(load_catalog())
    data["dealers"] = build_dealers(fake)
    data["customers"] = build_customers(rng, fake, data["dealers"])
    data["users"] = build_users(rng, fake, data["dealers"])
    data["machines"] = build_machines(rng, data["models"], data["customers"])
    return data


if __name__ == "__main__":
    data = generate()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, rows in data.items():
        (out / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{name:20s} {len(rows):5d}")
    trend = sum(1 for m in data["machines"] if m["production_batch"] == cfg.TREND_BATCH)
    print(f"\nTrend partisi {cfg.TREND_BATCH}: {trend} makina")
