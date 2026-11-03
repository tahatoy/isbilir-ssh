"""Adım 1.5d: Seed verisini SQL Server'a yükler.

Kullanım (repo kökünden):
    src/ai-service/.venv/Scripts/python data/seed/load_to_db.py           # veritabanı boşsa yükler
    src/ai-service/.venv/Scripts/python data/seed/load_to_db.py --reset   # önce tüm veriyi siler

Bağlantı bilgisi repo kökündeki .env dosyasındaki MSSQL_ODBC_CONNECTION_STRING'den okunur.
Tüm yükleme tek bir transaction içinde yapılır: bir hata olursa hiçbir şey yazılmaz.
"_truth" alanları veritabanına yazılmaz.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pyodbc
from dotenv import load_dotenv

from generate_operations import generate

REPO_ROOT = Path(__file__).resolve().parents[2]

# Silme sırası: önce bağımlı tablolar (foreign key kısıtları yüzünden)
DELETE_ORDER = [
    "ServiceRecordParts", "WarrantyClaims", "AuditLogs", "ApprovalRequests",
    "ServiceRecords", "Tickets", "Users", "Machines", "PartCompatibility",
    "ErrorCodes", "Customers", "Parts", "MachineModels", "Dealers",
]


def d(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def dt(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def insert(cur, table: str, columns: list[str], rows: list[tuple], identity: bool = False) -> None:
    if not rows:
        return
    cols = ", ".join(f"[{c}]" for c in columns)
    marks = ", ".join("?" for _ in columns)
    if identity:
        cur.execute(f"SET IDENTITY_INSERT [{table}] ON")
    cur.executemany(f"INSERT INTO [{table}] ({cols}) VALUES ({marks})", rows)
    if identity:
        cur.execute(f"SET IDENTITY_INSERT [{table}] OFF")
    print(f"  {table:22s} {len(rows):6d}")


def load(data: dict, cur) -> None:
    insert(cur, "Dealers", ["Id", "Name", "Region"],
           [(x["id"], x["name"], x["region"]) for x in data["dealers"]], identity=True)
    insert(cur, "MachineModels", ["Id", "Code", "Name", "Category", "WarrantyMonths"],
           [(x["id"], x["code"], x["name"], x["category"], x["warranty_months"]) for x in data["models"]],
           identity=True)
    insert(cur, "Parts", ["PartNo", "Name", "Price", "StockQty"],
           [(x["part_no"], x["name"], Decimal(str(x["price"])), x["stock_qty"]) for x in data["parts"]])
    insert(cur, "PartCompatibility", ["CompatibleModelsId", "CompatiblePartsPartNo"],
           [(x["model_id"], x["part_no"]) for x in data["part_compatibility"]])
    insert(cur, "ErrorCodes", ["ModelId", "Code", "Description", "Severity"],
           [(x["model_id"], x["code"], x["description"], x["severity"]) for x in data["error_codes"]])
    insert(cur, "Customers", ["Id", "Title", "TaxNo", "City", "PhoneNumber", "Email", "DealerId"],
           [(x["id"], x["title"], x["tax_no"], x["city"], x["phone_number"], x["email"], x["dealer_id"])
            for x in data["customers"]], identity=True)
    insert(cur, "Machines", ["SerialNo", "ModelId", "CustomerId", "SoldAt", "InstalledAt", "ProductionBatch"],
           [(x["serial_no"], x["model_id"], x["customer_id"], d(x["sold_at"]), d(x["installed_at"]),
             x["production_batch"]) for x in data["machines"]])
    insert(cur, "Users", ["Id", "FullName", "Role", "Department", "DealerId"],
           [(x["id"], x["full_name"], x["role"], x["department"], x["dealer_id"]) for x in data["users"]])
    insert(cur, "Tickets", ["Id", "Channel", "CustomerId", "SerialNo", "RawText", "Category", "Priority",
                            "AssignedTeam", "Status", "CreatedAt"],
           [(x["id"], x["channel"], x["customer_id"], x["serial_no"], x["raw_text"], x["category"],
             x["priority"], x["assigned_team"], x["status"], dt(x["created_at"])) for x in data["tickets"]],
           identity=True)
    insert(cur, "ServiceRecords", ["Id", "TicketId", "SerialNo", "TechnicianId", "Symptom", "ErrorCode",
                                   "Diagnosis", "ActionTaken", "DurationMin", "FirstTimeFix", "CreatedAt",
                                   "ClosedAt"],
           [(x["id"], x["ticket_id"], x["serial_no"], x["technician_id"], x["symptom"], x["error_code"],
             x["diagnosis"], x["action_taken"], x["duration_min"], x["first_time_fix"],
             dt(x["created_at"]), dt(x["closed_at"])) for x in data["service_records"]], identity=True)
    insert(cur, "ServiceRecordParts", ["ServiceRecordId", "PartNo", "Qty"],
           [(x["service_record_id"], x["part_no"], x["qty"]) for x in data["service_record_parts"]])
    insert(cur, "WarrantyClaims", ["Id", "SerialNo", "ServiceRecordId", "AiSuggestion", "AiReasoning",
                                   "Decision", "DecidedById", "DecidedAt", "CreatedAt"],
           [(x["id"], x["serial_no"], x["service_record_id"], x["ai_suggestion"], x["ai_reasoning"],
             x["decision"], x["decided_by_id"], dt(x["decided_at"]), dt(x["created_at"]))
            for x in data["warranty_claims"]], identity=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="İşbilir SSH seed verisini SQL Server'a yükler.")
    parser.add_argument("--reset", action="store_true", help="Yüklemeden önce tüm tablolardaki veriyi siler.")
    args = parser.parse_args()

    load_dotenv(REPO_ROOT / ".env")
    conn_str = os.getenv("MSSQL_ODBC_CONNECTION_STRING")
    if not conn_str:
        print("HATA: .env dosyasında MSSQL_ODBC_CONNECTION_STRING tanımlı değil.")
        return 1

    started = time.perf_counter()
    print("Veri üretiliyor...")
    data = generate()

    conn = pyodbc.connect(conn_str, autocommit=False)
    cur = conn.cursor()
    cur.fast_executemany = True
    try:
        existing = cur.execute("SELECT COUNT(*) FROM Dealers").fetchval()
        if existing and not args.reset:
            print(f"Veritabanında zaten veri var ({existing} bayi). Silip yeniden yüklemek için --reset kullan.")
            return 1
        if args.reset:
            print("Mevcut veri siliniyor...")
            for table in DELETE_ORDER:
                cur.execute(f"DELETE FROM [{table}]")
        print("Yükleniyor:")
        load(data, cur)
        conn.commit()
    except Exception:
        conn.rollback()
        print("HATA: yükleme geri alındı, veritabanında değişiklik yapılmadı.")
        raise
    finally:
        conn.close()

    print(f"Tamamlandı ({time.perf_counter() - started:.1f} sn).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
