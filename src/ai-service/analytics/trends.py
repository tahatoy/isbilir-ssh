"""Görev 5.3: Tekrarlayan arıza trendi tespiti (LLM yok, istatistik).

Her (model, üretim partisi, kök neden) grubu için son N aydaki arıza oranı (makine başına), aynı modelin diğer
partilerindeki orana göre karşılaştırılır. Oran kaldıracı (lift) ve Poisson tabanlı bir z skoru eşiği aşan
gruplar uyarı olur; artışın başladığı ay da bulunur. Kalite ve AR-GE'ye "bu partide bu arıza artıyor" bilgisini
erkenden verir.
"""
from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import date

from common.db import connect, rows_as_dicts


@dataclass
class TrendAlert:
    model_code: str
    production_batch: str
    diagnosis: str
    error_code: str | None
    recent_failures: int
    machines_in_batch: int
    rate_per_100: float
    baseline_rate_per_100: float
    lift: float
    z_score: float
    onset_month: str | None
    monthly: dict[str, int]
    message: str


def _months_back(today: date, n: int) -> list[str]:
    y, m = today.year, today.month
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return sorted(out)


def detect_trends(months: int = 8, min_failures: int = 8, min_lift: float = 2.0, min_z: float = 3.0,
                  today: date | None = None) -> list[TrendAlert]:
    today = today or date.today()
    window = _months_back(today, months)
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT ModelCode, ProductionBatch, Diagnosis, FORMAT(ServiceDate, 'yyyy-MM') AS Month, COUNT(*) AS N,
                   MAX(REPLACE(REPLACE(UPPER(ErrorCode), ' ', ''), '-', '')) AS Code
            FROM vw_ServiceRecords
            WHERE Diagnosis IS NOT NULL AND ServiceDate >= ?
            GROUP BY ModelCode, ProductionBatch, Diagnosis, FORMAT(ServiceDate, 'yyyy-MM')""", f"{window[0]}-01")
        failures = rows_as_dicts(cur)
        cur.execute("SELECT ModelCode, ProductionBatch, COUNT(*) AS N FROM vw_Machines GROUP BY ModelCode, ProductionBatch")
        machines = {(r["ModelCode"], r["ProductionBatch"]): r["N"] for r in rows_as_dicts(cur)}

    groups: dict[tuple, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    codes: dict[tuple, str] = {}
    for r in failures:
        key = (r["ModelCode"], r["ProductionBatch"], r["Diagnosis"])
        groups[key][r["Month"]] += r["N"]
        if r["Code"]:
            codes[key] = f"{r['Code'][0]}-{r['Code'][1:]}"
    model_machines = defaultdict(int)
    for (model, _), n in machines.items():
        model_machines[model] += n
    totals = defaultdict(int)   # (model, diagnosis) -> toplam arıza (tüm partiler)
    for (model, _, diag), monthly in groups.items():
        totals[(model, diag)] += sum(monthly.values())

    alerts: list[TrendAlert] = []
    for (model, batch, diag), monthly in groups.items():
        n = sum(monthly.values())
        batch_machines = machines.get((model, batch), 0)
        other_machines = model_machines[model] - batch_machines
        if n < min_failures or batch_machines == 0 or other_machines <= 0:
            continue
        rate = n / batch_machines
        base = (totals[(model, diag)] - n) / other_machines
        expected = base * batch_machines
        lift = rate / base if base > 0 else float("inf")
        z = (n - expected) / math.sqrt(expected) if expected > 0 else float("inf")
        if lift < min_lift or z < min_z:
            continue
        # Başlangıç ayı: aylık sayının beklenen aylık değerin 2 katını ilk aştığı ay
        per_month_expected = expected / months
        onset = next((m for m in window if monthly.get(m, 0) >= max(2, 2 * per_month_expected)), None)
        alerts.append(TrendAlert(
            model, batch, diag, codes.get((model, batch, diag)), n, batch_machines, round(100 * rate, 1),
            round(100 * base, 1), round(lift, 1) if lift != float("inf") else 999.0, round(z, 1) if z != float("inf") else 999.0,
            onset, {m: monthly.get(m, 0) for m in window},
            f"{model} / {batch} partisinde '{diag}' son {months} ayda {n} kez görüldü: 100 makinede "
            f"{100 * rate:.1f} (diğer partilerde {100 * base:.1f}, {lift:.1f} kat). Artış {onset or '?'} ayında başlıyor."))
    return sorted(alerts, key=lambda a: (-a.z_score, -a.lift))
