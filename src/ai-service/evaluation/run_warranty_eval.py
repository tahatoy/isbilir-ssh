"""Görev 3.4b: Garanti ön değerlendirme değerlendirmesi.

Seed'deki garanti taleplerinin "_truth" alanında doğru karar ve gerekçe var (Rejected: süre dolmuş ya da
kullanım kaynaklı neden). Örneklem /api/warranty-claims/{id}/assess?save=false ile değerlendirilir
(öneri kaydedilmez) ve AI önerisi doğru kararla karşılaştırılır.

Metrikler: kural uyum oranı (öneri = doğru karar), "NeedsReview" oranı (insana bırakılan), katman dağılımı
(kesin kural mı reddetti, LLM mi karar önerdi), ret gerekçesine göre isabet.

Çalıştırma: .venv/Scripts/python -m evaluation.run_warranty_eval --n 60 --api http://localhost:5090
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from common.config import EVAL_ROOT, REPO_ROOT
from evaluation.auth import api

CLAIMS = REPO_ROOT / "data" / "seed" / "out" / "warranty_claims.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=60)
    parser.add_argument("--api", default=None)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    claims = json.loads(CLAIMS.read_text(encoding="utf-8"))
    rng = random.Random(11)
    rejected = [c for c in claims if c["_truth"]["decision"] == "Rejected"]
    approved = [c for c in claims if c["_truth"]["decision"] == "Approved"]
    # Retler az (yaklaşık %5); örneklemde yarı yarıya temsil edilsin, yoksa "hep onayla" %95 skor alır.
    half = args.n // 2
    items = rng.sample(rejected, min(half, len(rejected))) + rng.sample(approved, args.n - min(half, len(rejected)))
    client = api("demo.garanti", args.api)

    def run(c: dict) -> dict:
        r = client.post(f"/api/warranty-claims/{c['id']}/assess", params={"save": False})
        return {"claim": c, "status": r.status_code, "pred": r.json() if r.status_code == 200 else {"error": r.text[:200]}}

    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(run, items))
    ok = [r for r in rows if r["status"] == 200]

    def correct(r):
        return r["pred"]["suggestion"] == r["claim"]["_truth"]["decision"]

    decided = [r for r in ok if r["pred"]["suggestion"] != "NeedsReview"]
    by_reason: dict[str, list[bool]] = {}
    for r in ok:
        by_reason.setdefault(r["claim"]["_truth"]["reason"], []).append(correct(r))
    report = {
        "n": len(ok),
        "agreement": round(sum(map(correct, ok)) / len(ok), 3) if ok else None,
        "agreement_when_decided": round(sum(map(correct, decided)) / len(decided), 3) if decided else None,
        "needs_review_rate": round(1 - len(decided) / len(ok), 3) if ok else None,
        "false_approvals": sum(1 for r in ok if r["pred"]["suggestion"] == "Approved" and r["claim"]["_truth"]["decision"] == "Rejected"),
        "false_rejections": sum(1 for r in ok if r["pred"]["suggestion"] == "Rejected" and r["claim"]["_truth"]["decision"] == "Approved"),
        "layer": dict(Counter(r["pred"]["layer"] for r in ok)),
        "by_truth_reason": {k: f"{sum(v)}/{len(v)}" for k, v in by_reason.items()},
        "confusion": dict(Counter(f"{r['claim']['_truth']['decision']}->{r['pred']['suggestion']}" for r in ok)),
        "cost_usd_total": round(sum(r["pred"].get("costUsd", 0) for r in ok), 5),
        "errors": [{"id": r["claim"]["id"], "truth": r["claim"]["_truth"], "pred": r["pred"].get("suggestion"),
                    "reasoning": r["pred"].get("reasoning", "")[:200]} for r in ok if not correct(r)][:30],
    }
    print(json.dumps({k: v for k, v in report.items() if k != "errors"}, ensure_ascii=False, indent=1))
    out = EVAL_ROOT / "results" / f"warranty_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Ayrıntılı sonuç: {out}")


if __name__ == "__main__":
    main()
