"""Görev 2.7b: Arama değerlendirmesi (Recall@5, MRR) ve yetki sızıntısı testi.

Metrikler:
  Recall@k : Doğru parça ilk k sonuç içinde mi? (soru başına 1/0, sonra ortalama)
  MRR      : Mean Reciprocal Rank. Doğru parça 1. sıradaysa 1, 2. sıradaysa 1/2, 3.'de 1/3 ...
             Gelmediyse 0. Doğrunun ne kadar ÜSTTE olduğunu ölçer.

Bir sonuç ne zaman "doğru" sayılır? Kaynak dosya aynıysa ve altın sette hata kodu belirtilmişse
parçanın hata kodu da aynıysa. (E-204 sorusuna E-207 bölümü gelirse yanlış sayılır.)

Her modu (vector, fulltext, hybrid, hybrid_code, +rerank) aynı soru setiyle çalıştırıp tablo halinde
karşılaştırır. Sonuç eval/results/ altına JSON olarak yazılır; CI'da eşik kontrolü bu dosyadan yapılır.

Çalıştırma (src/ai-service klasöründen):
    .venv/Scripts/python -m evaluation.run_retrieval_eval --split test
    .venv/Scripts/python -m evaluation.run_retrieval_eval --split dev --modes hybrid_code --rerank
    .venv/Scripts/python -m evaluation.run_retrieval_eval --leaks-only
Çıkış kodu: sızıntı varsa veya --min-recall eşiği tutmazsa 1 (CI için).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from common.config import EVAL_ROOT
from common.gemini import get_gemini
from retrieval.search import FULLTEXT_ERRORS, MODES, search

DATASETS = EVAL_ROOT / "datasets"
BASELINE = EVAL_ROOT / "baseline.json"
RESULTS = EVAL_ROOT / "results"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        sys.exit(f"{path} bulunamadı. Önce: python -m evaluation.build_gold_set")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def is_relevant(hit, relevant: list[dict]) -> bool:
    return any(hit.source_path == r["source_path"] and (r.get("error_code") is None or hit.error_code == r["error_code"])
               for r in relevant)


def first_relevant_rank(hits, relevant: list[dict]) -> int | None:
    for rank, hit in enumerate(hits, start=1):
        if is_relevant(hit, relevant):
            return rank
    return None


def evaluate_mode(items: list[dict], mode: str, rerank: bool, k: int, weights: dict | None = None) -> dict:
    # Sorgu embedding önbelleği her modda temizlenir; yoksa ilk mod API süresini öder, sonrakiler
    # önbellekten okur ve gecikme karşılaştırması haksız olur.
    get_gemini().embed_query.cache_clear()
    per_item, latencies = [], []
    for it in items:
        result = search(it["query"], it["role"], top_k=k, mode=mode, rerank=rerank, weights=weights)
        rank = first_relevant_rank(result.hits, it["relevant"])
        latencies.append(result.latency_ms)
        per_item.append({"id": it["id"], "kind": it["kind"], "rank": rank,
                         "top1": f"{result.hits[0].source_path} | {result.hits[0].section_path}" if result.hits else None})

    def summarize(rows: list[dict]) -> dict:
        n = len(rows) or 1
        return {"n": len(rows),
                "recall_at_k": round(sum(1 for r in rows if r["rank"]) / n, 3),
                "mrr": round(sum(1 / r["rank"] for r in rows if r["rank"]) / n, 3)}

    by_kind = {kind: summarize([r for r in per_item if r["kind"] == kind])
               for kind in sorted({r["kind"] for r in per_item})}
    latencies.sort()
    return {"mode": mode + ("+rerank" if rerank else ""), **summarize(per_item), "by_kind": by_kind,
            "p50_latency_ms": latencies[len(latencies) // 2] if latencies else 0,
            "failures": [r for r in per_item if not r["rank"]]}


def run_leak_tests(k: int = 10) -> list[dict]:
    """Her sızıntı testinde yasaklı dokümandan parça gelirse başarısız. Tüm modlar denenir:
    filtre her yöntemin SQL'inde ayrı ayrı uygulandığı için hepsinin ayrı kontrolü gerekir."""
    failures = []
    for t in load_jsonl(DATASETS / "leak_tests.jsonl"):
        for mode in MODES:
            hits = search(t["query"], t["role"], top_k=k, mode=mode).hits
            leaked = [h.section_path for h in hits if h.source_path == t["forbidden_source"]]
            if leaked:
                failures.append({"id": t["id"], "mode": mode, "role": t["role"], "leaked": leaked})
    return failures


def print_table(reports: list[dict], k: int) -> None:
    kinds = sorted({kind for r in reports for kind in r["by_kind"]})
    header = f"{'mod':<20}{'Recall@' + str(k):>10}{'MRR':>8}" + "".join(f"{kind:>12}" for kind in kinds) + f"{'p50 ms':>9}"
    print("\n" + header + "\n" + "-" * len(header))
    for r in reports:
        cols = "".join(f"{r['by_kind'].get(kind, {}).get('recall_at_k', 0):>12.3f}" for kind in kinds)
        print(f"{r['mode']:<20}{r['recall_at_k']:>10.3f}{r['mrr']:>8.3f}{cols}{r['p50_latency_ms']:>9}")
    print("(tür sütunları = o türdeki Recall@k)\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Arama değerlendirmesi")
    parser.add_argument("--split", choices=["dev", "test", "all"], default="test")
    parser.add_argument("--modes", nargs="+", default=list(MODES), choices=list(MODES))
    parser.add_argument("--rerank", action="store_true", help="hybrid_code + LLM rerank satırını da ekle")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--leaks-only", action="store_true")
    parser.add_argument("--fulltext-weight", type=float, default=None,
                        help="RRF'de tam metin ağırlığı (yalnızca --split dev üzerinde ayarlayın)")
    parser.add_argument("--subset", type=int, default=None,
                        help="Hızlı alt küme: her türden eşit sayıda, toplam yaklaşık N soru (PR kontrolü için 30)")
    parser.add_argument("--baseline", action="store_true",
                        help="eval/baseline.json ile karşılaştır: bir metrik 3 puandan fazla düşerse çıkış 1")
    parser.add_argument("--write-baseline", action="store_true", help="Bu çalıştırmayı yeni referans olarak kaydet")
    parser.add_argument("--min-recall", type=float, default=None, help="hybrid_code Recall@k bu değerin altındaysa çıkış 1")
    args = parser.parse_args()

    leak_failures = run_leak_tests()
    print(f"Yetki sızıntısı testi: {'GEÇTİ' if not leak_failures else 'BAŞARISIZ'}")
    for f in leak_failures:
        print(f"  ! {f}")
    if args.leaks_only:
        sys.exit(1 if leak_failures else 0)

    items = load_jsonl(DATASETS / "retrieval_gold.jsonl")
    if args.split != "all":
        items = [it for it in items if it["split"] == args.split]
    if args.subset:
        kinds = sorted({it["kind"] for it in items})
        per_kind = max(1, args.subset // len(kinds))
        items = [it for kind in kinds for it in [x for x in items if x["kind"] == kind][:per_kind]]
    print(f"{len(items)} soru ({args.split}) değerlendiriliyor...")

    weights = None
    if args.fulltext_weight is not None:
        from retrieval.search import DEFAULT_WEIGHTS
        weights = {**DEFAULT_WEIGHTS, "fulltext": args.fulltext_weight}
        print(f"RRF ağırlıkları: {weights}")
    reports = []
    for mode in args.modes:
        started = time.perf_counter()
        reports.append(evaluate_mode(items, mode, rerank=False, k=args.k, weights=weights))
        print(f"  {mode}: {time.perf_counter() - started:.1f} sn")
    if args.rerank:
        reports.append(evaluate_mode(items, "hybrid_code", rerank=True, k=args.k, weights=weights))
    print_table(reports, args.k)
    if FULLTEXT_ERRORS["count"]:
        print(f"UYARI: {FULLTEXT_ERRORS['count']} sorguda tam metin araması hata verdi; fulltext/hybrid "
              f"sonuçları eksik. Son hata: {FULLTEXT_ERRORS['last']}\n")

    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / f"retrieval_{args.split}_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(json.dumps({"split": args.split, "k": args.k, "reports": reports, "leak_failures": leak_failures},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Ayrıntılı sonuç: {out}")
    st = get_gemini().stats
    print(f"Embedding: {st['embed_api_texts']} metin API'ye gitti (ücretli), {st['embed_cache_hits']} önbellekten "
          f"(ücretsiz). Not: önbellekten gelen sorgularda p50 süresi API gecikmesini içermez.")

    exit_code = 1 if leak_failures else 0
    key = f"{args.split}{'_subset' + str(args.subset) if args.subset else ''}"
    if args.write_baseline:
        data = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        data[key] = {r["mode"]: {"recall_at_k": r["recall_at_k"], "mrr": r["mrr"]} for r in reports}
        BASELINE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Referans kaydedildi: {BASELINE} [{key}]")
    if args.baseline:
        ref = json.loads(BASELINE.read_text(encoding="utf-8")).get(key, {}) if BASELINE.exists() else {}
        if not ref:
            print(f"Referans bulunamadı ({key}); önce --write-baseline ile kaydedin.")
        for r in reports:
            base = ref.get(r["mode"])
            if not base:
                continue
            for metric in ("recall_at_k", "mrr"):
                drop = base[metric] - r[metric]
                if drop > 0.03:
                    print(f"GERİLEME: {r['mode']} {metric} {base[metric]:.3f} -> {r[metric]:.3f} (-{drop:.3f})")
                    exit_code = 1
        if exit_code == 0 and ref:
            print("Referansa göre gerileme yok (eşik: 3 puan).")
    if args.min_recall is not None:
        main_report = next((r for r in reports if r["mode"] == "hybrid_code"), None)
        if main_report and main_report["recall_at_k"] < args.min_recall:
            print(f"hybrid_code Recall@{args.k} = {main_report['recall_at_k']} < eşik {args.min_recall}")
            exit_code = 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
