"""catalog.yaml tutarlılık kontrolü.

Kullanım (repo kökünden):  python data/seed/validate_catalog.py
Kontroller:
  - Her hata kodunun likely_causes ağırlıklarının toplamı 1.0 mı?
  - Bir modelde aynı hata kodu iki kez tanımlanmış mı?
  - Severity değeri geçerli mi (Low, Medium, High, Critical)?
  - Nedenlerde geçen her parça katalogda tanımlı mı ve o modelle uyumlu mu?
  - Parça numaraları benzersiz mi?
"""
import sys
from pathlib import Path

import yaml

CATALOG = Path(__file__).with_name("catalog.yaml")
SEVERITIES = {"Low", "Medium", "High", "Critical"}


def validate(catalog: dict) -> list[str]:
    errors: list[str] = []
    parts = {}
    for p in catalog["parts"]:
        if p["part_no"] in parts:
            errors.append(f"Tekrar eden parça numarası: {p['part_no']}")
        parts[p["part_no"]] = p

    model_codes = {m["code"] for m in catalog["models"]}
    for p in parts.values():
        for m in p["compatible_models"]:
            if m not in model_codes:
                errors.append(f"{p['part_no']}: bilinmeyen model {m}")

    for model in catalog["models"]:
        codes = [e["code"] for e in model["error_codes"]]
        for dup in {c for c in codes if codes.count(c) > 1}:
            errors.append(f"{model['code']}: hata kodu {dup} birden fazla tanımlı")

        for err in model["error_codes"]:
            where = f"{model['code']} {err['code']}"
            if err["severity"] not in SEVERITIES:
                errors.append(f"{where}: geçersiz severity '{err['severity']}'")
            total = round(sum(c["weight"] for c in err["likely_causes"]), 6)
            if total != 1.0:
                errors.append(f"{where}: weight toplamı {total} (1.0 olmalı)")
            for cause in err["likely_causes"]:
                for part_no in cause["parts"]:
                    if part_no not in parts:
                        errors.append(f"{where}: tanımsız parça {part_no}")
                    elif model["code"] not in parts[part_no]["compatible_models"]:
                        errors.append(f"{where}: {part_no} bu modelle uyumlu değil")
    return errors


if __name__ == "__main__":
    data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    problems = validate(data)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    n_codes = sum(len(m["error_codes"]) for m in data["models"])
    print(f"Katalog geçerli: {len(data['models'])} model, {n_codes} hata kodu, {len(data['parts'])} parça.")
