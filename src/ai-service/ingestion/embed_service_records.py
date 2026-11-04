"""Görev 2.6a: Kapanmış servis kayıtlarını embed eder (benzer arıza araması için).

Her kayıt için tek bir "vaka metni" oluşturulur: model + hata kodu + belirti + teşhis + yapılan işlem.
Bu metin Gemini ile 768 boyutlu vektöre çevrilir ve ServiceRecords.CaseEmbedding kolonuna yazılır.

Neden SEMANTIC_SIMILARITY? Doküman aramasında soru ile cevap farklı türde metinlerdir
(RETRIEVAL_QUERY / RETRIEVAL_DOCUMENT). Burada ise "vaka" ile "yeni vaka" aynı türdür; simetrik
benzerlik görev tipi daha uygundur. Sorgu tarafı da (similar_cases.py) aynı tipi kullanır.

Çalıştırma (src/ai-service klasöründen):
    .venv/Scripts/python -m ingestion.embed_service_records          # yalnız eksikler
    .venv/Scripts/python -m ingestion.embed_service_records --force  # hepsini yeniden
"""
from __future__ import annotations

import argparse
import time

from common.config import get_settings
from common.db import connect, vector_literal
from common.gemini import DailyQuotaExceeded, get_gemini

TASK_TYPE = "SEMANTIC_SIMILARITY"


def case_text(model_code: str, error_code: str | None, symptom: str, diagnosis: str | None,
              action: str | None) -> str:
    """Vaka metni. Sorgu metni de benzer kalıpta kurulur (bkz. similar_cases.query_text)."""
    parts = [f"Model: {model_code}"]
    if error_code:
        parts.append(f"Hata kodu: {error_code}")
    parts.append(f"Belirti: {symptom}")
    if diagnosis:
        parts.append(f"Teşhis: {diagnosis}")
    if action:
        parts.append(f"Yapılan işlem: {action}")
    return "\n".join(parts)


def embed_records(force: bool = False, batch_size: int = 50, limit: int | None = None) -> None:
    gemini = get_gemini()
    dim = get_settings().embedding_dim
    where = "sr.ClosedAt IS NOT NULL AND sr.Diagnosis IS NOT NULL"
    if not force:
        where += " AND sr.CaseEmbedding IS NULL"

    with connect() as conn:
        rows = conn.cursor().execute(f"""
            SELECT {f"TOP ({int(limit)})" if limit else ""} sr.Id, mm.Code AS ModelCode, sr.ErrorCode, sr.Symptom, sr.Diagnosis, sr.ActionTaken
            FROM ServiceRecords sr
            JOIN Machines m ON m.SerialNo = sr.SerialNo
            JOIN MachineModels mm ON mm.Id = m.ModelId
            WHERE {where}
            ORDER BY sr.ClosedAt DESC""").fetchall()  # en yeni vakalar önce: trend en güncel veride

    if not rows:
        print("Embed edilecek servis kaydı yok.")
        return

    print(f"{len(rows)} servis kaydı embed edilecek ({gemini.embedding_model}, {dim} boyut)...")
    started = time.perf_counter()
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        texts = [case_text(r.ModelCode, r.ErrorCode, r.Symptom, r.Diagnosis, r.ActionTaken) for r in batch]
        vectors = gemini.embed(texts, TASK_TYPE)
        with connect() as conn:  # her parti ayrı transaction: yarıda kalırsa yapılan kısım korunur
            conn.cursor().executemany(
                f"UPDATE ServiceRecords SET CaseEmbedding = CAST(CAST(? AS NVARCHAR(MAX)) AS VECTOR({dim})) WHERE Id = ?",
                [(vector_literal(v), r.Id) for v, r in zip(vectors, batch)])
        done = min(i + batch_size, len(rows))
        if done % 500 < batch_size or done == len(rows):
            print(f"  {done}/{len(rows)}")
    print(f"Tamamlandı ({time.perf_counter() - started:.1f} sn).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Servis kayıtlarını benzer arıza araması için embed eder.")
    parser.add_argument("--force", action="store_true", help="Daha önce embed edilenleri de yeniden işle.")
    parser.add_argument("--limit", type=int, default=None, help="En fazla bu kadar kayıt işle (kota için).")
    args = parser.parse_args()
    try:
        embed_records(args.force, limit=args.limit)
    except DailyQuotaExceeded as exc:
        raise SystemExit(f"\n{exc}")


if __name__ == "__main__":
    main()
