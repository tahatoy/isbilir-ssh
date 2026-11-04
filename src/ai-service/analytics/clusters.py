"""Görev 5.3b: Arıza nedenlerini anlamsal olarak kümeleme.

Farklı kelimelerle yazılmış ama aynı türden nedenler (ör. "Yağ filtresi tıkalı", "Hidrolik filtre tıkalı",
"Hava emiş filtresi tıkalı") embedding benzerliğiyle gruplanır. Yöneticiye "hangi arıza ailesi büyüyor" sorusunun
cevabını verir. Basit, açıklanabilir bir yöntem: benzerlik eşiğiyle açgözlü (greedy) birleştirme.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.db import connect, rows_as_dicts
from common.gemini import get_gemini


@dataclass
class CauseCluster:
    label: str
    total: int
    members: list[dict]
    models: dict[str, int]


def _cos(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))   # vektörler L2 normalize


def cluster_causes(threshold: float = 0.86, months: int = 12) -> list[CauseCluster]:
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("""SELECT Diagnosis, ModelCode, COUNT(*) AS N FROM vw_ServiceRecords
                       WHERE Diagnosis IS NOT NULL AND ServiceDate >= DATEADD(MONTH, ?, GETDATE())
                       GROUP BY Diagnosis, ModelCode""", -months)
        rows = rows_as_dicts(cur)
    by_diag: dict[str, dict] = {}
    for r in rows:
        d = by_diag.setdefault(r["Diagnosis"], {"diagnosis": r["Diagnosis"], "count": 0, "models": {}})
        d["count"] += r["N"]
        d["models"][r["ModelCode"]] = d["models"].get(r["ModelCode"], 0) + r["N"]
    items = sorted(by_diag.values(), key=lambda d: -d["count"])
    vectors = get_gemini().embed([d["diagnosis"] for d in items], "SEMANTIC_SIMILARITY") if items else []

    clusters: list[dict] = []
    for item, vec in zip(items, vectors):
        best = max(clusters, key=lambda c: _cos(c["centroid"], vec), default=None)
        if best and _cos(best["centroid"], vec) >= threshold:
            best["members"].append(item)
        else:
            clusters.append({"centroid": vec, "members": [item]})
    out = []
    for c in clusters:
        models: dict[str, int] = {}
        for m in c["members"]:
            for k, v in m["models"].items():
                models[k] = models.get(k, 0) + v
        out.append(CauseCluster(label=c["members"][0]["diagnosis"], total=sum(m["count"] for m in c["members"]),
                                members=[{"diagnosis": m["diagnosis"], "count": m["count"]} for m in c["members"]],
                                models=models))
    return sorted(out, key=lambda c: -c.total)
