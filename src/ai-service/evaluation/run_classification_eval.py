"""Görev 3.2b: Talep sınıflandırma değerlendirmesi.

Seed verisindeki talepler "_truth" alanında doğru kategori, öncelik, seri no ve hata kodunu taşır (bu alanlar
veritabanına yazılmaz). Örneklem .NET'in /api/tickets/classify-preview uç noktasına gönderilir (kaydetmez),
sonuç doğru cevapla karşılaştırılır.

Metrikler:
  Kategori : doğruluk + sınıf bazında precision / recall / F1
  Öncelik  : doğruluk (kural + LLM birlikte)
  Hata kodu: doğruluk (doğru cevapta kod olan talepler)
  Seri no  : metinde yazan seri no'nun tam eşleşmesi; metinde yoksa müşteri filosundan çıkarımın isabeti

Çalıştırma: .venv/Scripts/python -m evaluation.run_classification_eval --split test --n 150 --api http://localhost:5090
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from common.config import EVAL_ROOT, REPO_ROOT
from evaluation.auth import api

TICKETS = REPO_ROOT / "data" / "seed" / "out" / "tickets.json"
CATEGORIES = ["Malfunction", "Warranty", "SparePart", "Complaint"]


def split_of(ticket_id: int) -> str:
    return "dev" if int(hashlib.sha256(f"ticket-{ticket_id}".encode()).hexdigest(), 16) % 10 < 3 else "test"


def sample(split: str, n: int, seed: int = 7) -> list[dict]:
    tickets = [t for t in json.loads(TICKETS.read_text(encoding="utf-8")) if t["_truth"].get("category")]
    pool = [t for t in tickets if split == "all" or split_of(t["id"]) == split]
    rng = random.Random(seed)
    # Az görülen kategoriler (şikayet, yedek parça) örneklemde temsil edilsin: kategori başına en az n/8
    by_cat: dict[str, list[dict]] = {}
    for t in pool:
        by_cat.setdefault(t["_truth"]["category"], []).append(t)
    chosen: list[dict] = []
    for cat, items in by_cat.items():
        chosen += rng.sample(items, min(len(items), max(n // 8, 1)))
    rest = [t for t in pool if t not in chosen]
    chosen += rng.sample(rest, max(0, n - len(chosen)))
    return chosen[:n]


def prf(pairs: list[tuple[str, str]], label: str) -> dict:
    tp = sum(1 for y, p in pairs if y == label and p == label)
    fp = sum(1 for y, p in pairs if y != label and p == label)
    fn = sum(1 for y, p in pairs if y == label and p != label)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"support": tp + fn, "precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test", "all"], default="test")
    parser.add_argument("--n", type=int, default=150)
    parser.add_argument("--api", default=None)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    items = sample(args.split, args.n)
    client = api("demo.temsilci", args.api)

    def run(t: dict) -> dict:
        r = client.post("/api/tickets/classify-preview", json={"rawText": t["raw_text"], "customerId": t["customer_id"]})
        return {"ticket": t, "status": r.status_code, "pred": r.json() if r.status_code == 200 else {"error": r.text[:200]}}

    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(run, items))
    ok = [r for r in rows if r["status"] == 200]
    print(f"{len(ok)}/{len(rows)} istek başarılı ({args.split}).")

    cat_pairs = [(r["ticket"]["_truth"]["category"], r["pred"]["category"]) for r in ok]
    pri_pairs = [(r["ticket"]["_truth"]["priority"], r["pred"]["priority"]) for r in ok]
    code_rows = [r for r in ok if r["ticket"]["_truth"].get("error_code")]
    serial_text = [r for r in ok if r["ticket"]["_truth"].get("serial_in_text")]
    serial_inferred = [r for r in ok if not r["ticket"]["_truth"].get("serial_in_text") and r["pred"].get("serialNo")]

    def acc(pairs): return round(sum(1 for y, p in pairs if y == p) / len(pairs), 3) if pairs else None

    report = {
        "split": args.split, "n": len(ok),
        "category_accuracy": acc(cat_pairs),
        "category": {c: prf(cat_pairs, c) for c in CATEGORIES},
        "priority_accuracy": acc(pri_pairs),
        "priority_source": dict(Counter(r["pred"]["prioritySource"] for r in ok)),
        "error_code_accuracy": acc([(r["ticket"]["_truth"]["error_code"], r["pred"].get("errorCode")) for r in code_rows]),
        "serial_in_text_exact": acc([(r["ticket"]["_truth"]["serial_no"], r["pred"].get("serialNo")) for r in serial_text]),
        "serial_inferred_precision": acc([(r["ticket"]["_truth"]["serial_no"], r["pred"]["serialNo"]) for r in serial_inferred]),
        "serial_inferred_count": len(serial_inferred),
        "cost_usd_total": round(sum(r["pred"].get("costUsd", 0) for r in ok), 5),
        "latency_ms_p50": sorted(r["pred"].get("latencyMs", 0) for r in ok)[len(ok) // 2] if ok else None,
        "confusion": dict(Counter(f"{y}->{p}" for y, p in cat_pairs if y != p)),
        "errors": [{"id": r["ticket"]["id"], "text": r["ticket"]["raw_text"][:120], "truth": r["ticket"]["_truth"]["category"],
                    "pred": r["pred"].get("category"), "truth_pri": r["ticket"]["_truth"]["priority"],
                    "pred_pri": r["pred"].get("priority"), "code": r["pred"].get("errorCode"),
                    "truth_code": r["ticket"]["_truth"].get("error_code")}
                   for r in ok if r["ticket"]["_truth"]["category"] != r["pred"]["category"]
                   or r["ticket"]["_truth"]["priority"] != r["pred"]["priority"]][:40],
    }
    print(json.dumps({k: v for k, v in report.items() if k != "errors"}, ensure_ascii=False, indent=1))
    out = EVAL_ROOT / "results" / f"classification_{args.split}_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Ayrıntılı sonuç: {out}")


if __name__ == "__main__":
    main()
