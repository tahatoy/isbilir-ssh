"""Görev 2.6b: Benzer arıza araması.

Teknisyen bir belirti yazar ("X-300 pres yavaşladı, E-204 veriyor"). Geçmişte kapanmış servis
kayıtlarından en benzerleri bulunur: ne teşhis konmuş, ne yapılmış, hangi parça değişmiş.
Ayrıca en yakın 30 vakanın teşhis dağılımı özetlenir. Gizli trend (P-2025-07 partisinde pompa
contası) burada kendini "en sık teşhis" olarak göstermeye başlar.

Yetki: Bayi teknisyeni yalnızca kendi bayisinin müşterilerine ait kayıtları görür
(Machines -> Customers.DealerId). Filtre SQL'in içindedir; bayi kimliği yoksa hiçbir sonuç dönmez.
"""
from __future__ import annotations

import logging
import time
from collections import Counter
from dataclasses import dataclass, field

from common.config import get_settings
from common.db import connect, rows_as_dicts, vector_literal
from common.gemini import get_gemini
from retrieval.query_parsing import split_codes
from retrieval.search import known_codes

TASK_TYPE = "SEMANTIC_SIMILARITY"   # embed_service_records.py ile aynı olmalı
SUMMARY_POOL = 30                   # teşhis dağılımı için bakılan komşu sayısı
DEALER_ROLE = "DealerTechnician"
log = logging.getLogger(__name__)


@dataclass
class SimilarCase:
    service_record_id: int
    serial_no: str
    model_code: str
    production_batch: str
    error_code: str | None
    symptom: str
    diagnosis: str | None
    action_taken: str | None
    first_time_fix: bool | None
    closed_at: str | None
    similarity: float | None          # embedding servisi yoksa None
    parts: list[dict] = field(default_factory=list)


@dataclass
class CauseStat:
    diagnosis: str
    count: int
    share: float


@dataclass
class SimilarCasesResult:
    cases: list[SimilarCase]
    causes: list[CauseStat]
    model_code: str | None
    error_codes: list[str]
    latency_ms: int
    degraded: bool = False             # True: anlamsal arama yapılamadı, kod + tarihe göre döndü


def query_text(symptom: str, model_code: str | None, error_codes: list[str]) -> str:
    parts = []
    if model_code:
        parts.append(f"Model: {model_code}")
    if error_codes:
        parts.append(f"Hata kodu: {', '.join(error_codes)}")
    parts.append(f"Belirti: {symptom}")
    return "\n".join(parts)


def find_similar_cases(symptom: str, role: str, dealer_id: int | None, model_code: str | None = None,
                       top_k: int = 5) -> SimilarCasesResult:
    started = time.perf_counter()
    models, error_to_model = known_codes()
    found_models, error_codes = split_codes(symptom, set(models), set(error_to_model))
    if model_code is None:
        model_code = found_models[0] if found_models else (error_to_model[error_codes[0]] if error_codes else None)

    def empty() -> SimilarCasesResult:
        return SimilarCasesResult([], [], model_code, error_codes, int((time.perf_counter() - started) * 1000))

    is_dealer = role == DEALER_ROLE
    if is_dealer and dealer_id is None:
        return empty()   # bayisi bilinmeyen bayi kullanıcısı hiçbir şey görmez

    dim = get_settings().embedding_dim
    # Embedding servisi yanıt vermezse uç nokta çökmesin: hata kodu + en yeni kayıtlarla devam edilir
    # ve yanıtta degraded=true döner. Teknisyen boş ekran yerine en azından aynı koddaki son vakaları görür.
    try:
        vector = vector_literal(get_gemini().embed([query_text(symptom, model_code, error_codes)], TASK_TYPE,
                                                   attempts=3)[0])
    except Exception as exc:
        log.warning("Embedding alınamadı, anlamsal olmayan aramaya düşülüyor: %s", exc)
        vector = None
    first_code = error_codes[0] if error_codes else None
    pool = max(top_k, SUMMARY_POOL)

    # Aynı hata kodlu vakalar önce gelir (kesin sinyal), sonra kosinüs uzaklığına göre sıralanır.
    distance_sql = (f"VECTOR_DISTANCE('cosine', sr.CaseEmbedding, CAST(CAST(? AS NVARCHAR(MAX)) AS VECTOR({dim})))"
                    if vector else "CAST(NULL AS FLOAT)")
    sql = f"""
        SELECT TOP (?) sr.Id, sr.SerialNo, mm.Code AS ModelCode, m.ProductionBatch, sr.ErrorCode,
               sr.Symptom, sr.Diagnosis, sr.ActionTaken, sr.FirstTimeFix, sr.ClosedAt,
               {distance_sql} AS Distance
        FROM ServiceRecords sr
        JOIN Machines m ON m.SerialNo = sr.SerialNo
        JOIN MachineModels mm ON mm.Id = m.ModelId
        JOIN Customers c ON c.Id = m.CustomerId
        WHERE {"sr.CaseEmbedding IS NOT NULL" if vector else "sr.ClosedAt IS NOT NULL AND sr.Diagnosis IS NOT NULL"}
          AND (? IS NULL OR mm.Code = ?)
          AND (? = 0 OR c.DealerId = ?)
        ORDER BY CASE WHEN ? IS NOT NULL AND sr.ErrorCode = ? THEN 0 ELSE 1 END,
                 {"Distance" if vector else "sr.ClosedAt DESC"}
    """
    params = [pool] + ([vector] if vector else []) + [model_code, model_code, 1 if is_dealer else 0, dealer_id,
                                                      first_code, first_code]
    with connect() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        rows = rows_as_dicts(cur)
        if not rows:
            return empty()

        top = rows[:top_k]
        ids = [r["Id"] for r in top]
        placeholders = ",".join("?" * len(ids))
        cur.execute(f"""
            SELECT srp.ServiceRecordId, srp.PartNo, p.Name, srp.Qty
            FROM ServiceRecordParts srp JOIN Parts p ON p.PartNo = srp.PartNo
            WHERE srp.ServiceRecordId IN ({placeholders})""", *ids)
        parts_by_record: dict[int, list[dict]] = {}
        for p in rows_as_dicts(cur):
            parts_by_record.setdefault(p["ServiceRecordId"], []).append(
                {"part_no": p["PartNo"], "name": p["Name"], "qty": p["Qty"]})

    cases = [SimilarCase(
        service_record_id=r["Id"], serial_no=r["SerialNo"], model_code=r["ModelCode"],
        production_batch=r["ProductionBatch"], error_code=r["ErrorCode"], symptom=r["Symptom"],
        diagnosis=r["Diagnosis"], action_taken=r["ActionTaken"], first_time_fix=r["FirstTimeFix"],
        closed_at=r["ClosedAt"].isoformat() if r["ClosedAt"] else None,
        similarity=round(1.0 - float(r["Distance"]), 4) if r["Distance"] is not None else None,
        parts=parts_by_record.get(r["Id"], [])) for r in top]

    counter = Counter(r["Diagnosis"] for r in rows if r["Diagnosis"])
    total = sum(counter.values())
    causes = [CauseStat(d, n, round(n / total, 3)) for d, n in counter.most_common(5)]
    return SimilarCasesResult(cases, causes, model_code, error_codes, int((time.perf_counter() - started) * 1000),
                              degraded=vector is None)


if __name__ == "__main__":
    # Teşhis: python -m retrieval.similar_cases "X-300 E-204 basınç düşük"
    import sys

    t = time.perf_counter()
    print("1) DB kodları okunuyor...", flush=True)
    known_codes()
    print(f"   {time.perf_counter() - t:.1f} sn", flush=True)

    t = time.perf_counter()
    print("2) Gemini embedding...", flush=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    get_gemini().embed(["deneme"], TASK_TYPE, attempts=2)
    print(f"   {time.perf_counter() - t:.1f} sn", flush=True)

    t = time.perf_counter()
    print("3) Benzer vaka sorgusu...", flush=True)
    r = find_similar_cases(" ".join(sys.argv[1:]) or "X-300 E-204 basınç düşük", "FieldTechnician", None)
    print(f"   {time.perf_counter() - t:.1f} sn, {len(r.cases)} vaka", flush=True)
    for c in r.causes:
        print(f"   {c.share:>6.1%}  {c.diagnosis}")
