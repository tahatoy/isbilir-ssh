"""Görev 5.2: Yönetici analizi (text-to-SQL).

Akış: soru -> LLM SQL üretir -> sql_guard doğrular -> isbilir_analytics kullanıcısı adına (yalnızca view okuma
yetkisi) çalıştırılır -> sonuç tablosu + LLM'in sayılara dayalı kısa Türkçe yorumu.
SQL hata verirse hata mesajı modele bir kez geri verilir ve düzeltmesi istenir (self-correction).
"""
from __future__ import annotations

import datetime as dt
import decimal
import json
import time
from dataclasses import dataclass, field

import pyodbc

from analytics.schema import SCHEMA
from analytics.sql_guard import SqlRejected, validate
from common.db import connect
from common.llm import ChatUsage, get_chat_model

SQL_SYSTEM = f"""Sen SQL Server (T-SQL) uzmanı bir veri analistisin. Satış sonrası hizmetler yöneticisinin sorusunu
yalnızca aşağıdaki view'ları kullanan TEK bir SELECT sorgusuna çevir.
{SCHEMA}
Kurallar:
- Yalnızca bu view'lar. Başka tablo, sistem tablosu, INSERT/UPDATE/DELETE/EXEC yok. Soru bunları gerektiriyorsa
  {{"sql": null, "explanation": "neden yapılamadığı"}} döndür.
- Oran sorularında payda için vw_Machines'teki makine sayısını kullan (ör. partideki makine başına arıza).
- Zaman kırılımında FORMAT(ServiceDate, 'yyyy-MM') kullan. Bugünün tarihi: {{today}}.
- Metin karşılaştırmalarında Diagnosis için LIKE N'%...%' kullan; ErrorCode yazım farklı olabilir:
  REPLACE(REPLACE(UPPER(ErrorCode),' ',''),'-','') = 'E204' gibi normalize et.
- "Hangi partide/bölgede/modelde arttı", "artış" gibi sorularda ay ay döküm VERME: son 6 ayı önceki 12 ayla
  karşılaştır, her grup için makine başına oranı (vw_Machines'ten makine sayısı) iki dönemde hesapla ve
  artışa göre azalan sırala; ilk satır cevabın kendisi olsun. Gerekirse CTE (WITH) kullan.
- Arıza türü ifadeleri (ör. "hidrolik pompa") için Diagnosis LIKE ile ara; Symptom'a bakma (belirti gürültülüdür).
- Sonuç en fazla 50 satır olsun (TOP 50), anlamlı sırala; cevap ilk satırlarda olmalı.
Yanıt yalnızca JSON: {{"sql": "...", "explanation": "sorgunun ne yaptığı, tek cümle"}}"""

ANSWER_SYSTEM = """Sen bir veri analistisin. Yöneticinin sorusunu, verilen sorgu sonucuna dayanarak 2-4 cümlelik net
Türkçe bir cevapla yanıtla. Yalnızca tablodaki sayıları kullan, tahmin ekleme. Belirgin bir artış/aykırılık varsa
bunu vurgula. Tablo boşsa veri bulunamadığını söyle."""


@dataclass
class AnalyticsAnswer:
    question: str
    sql: str | None
    explanation: str
    columns: list[str]
    rows: list[list]
    answer: str
    usage: ChatUsage
    attempts: int
    error: str | None = None
    latency_ms: int = 0
    warnings: list[str] = field(default_factory=list)


def _plain(v):
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()
    return v


def run_readonly(sql: str, timeout_s: int = 15) -> tuple[list[str], list[list]]:
    """Doğrulanmış sorguyu yalnızca view okuma yetkisi olan kullanıcı adına çalıştırır."""
    with connect() as conn:
        conn.timeout = timeout_s
        cur = conn.cursor()
        cur.execute("EXECUTE AS USER = 'isbilir_analytics';")
        try:
            cur.execute(sql)
            columns = [c[0] for c in cur.description] if cur.description else []
            rows = [[_plain(v) for v in r] for r in cur.fetchmany(500)]
        finally:
            cur.execute("REVERT;")
        conn.rollback()   # okuma dışında bir şey olduysa bile geri alınır
    return columns, rows


def _parse_json(text: str) -> dict:
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`").removeprefix("json").strip()
    return json.loads(t)


def ask(question: str) -> AnalyticsAnswer:
    started = time.perf_counter()
    model = get_chat_model()
    usage = ChatUsage(model=model.model, provider=model.provider)
    messages = [{"role": "system", "content": SQL_SYSTEM.replace("{today}", dt.date.today().isoformat())},
                {"role": "user", "content": question}]
    sql, explanation, error, columns, rows = None, "", None, [], []
    attempts = 0
    for attempts in (1, 2):
        result = model.chat(messages, temperature=0.0, json_mode=True)
        usage.add(result.usage)
        try:
            data = _parse_json(result.content)
        except json.JSONDecodeError:
            error = "Model geçerli JSON döndürmedi."
            break
        explanation = str(data.get("explanation") or "")
        if not data.get("sql"):
            error = explanation or "Bu soru izin verilen verilerle yanıtlanamıyor."
            break
        try:
            sql = validate(data["sql"])
            columns, rows = run_readonly(sql)
            error = None
            break
        except (SqlRejected, pyodbc.Error) as exc:
            error = str(exc)[:400]
            # Hatayı modele geri ver, bir kez düzeltmesini iste
            messages += [result.assistant_message,
                         {"role": "user", "content": f"Bu sorgu reddedildi ya da hata verdi: {error}. Kurallara uyan düzeltilmiş JSON döndür."}]
            sql = None

    if error:
        answer = f"Soru yanıtlanamadı: {error}"
    else:
        preview = {"columns": columns, "rows": rows[:50], "total_rows": len(rows)}
        summary = model.chat([{"role": "system", "content": ANSWER_SYSTEM},
                              {"role": "user", "content": f"Soru: {question}\nSorgu sonucu: {json.dumps(preview, ensure_ascii=False, default=str)}"}],
                             temperature=0.1)
        usage.add(summary.usage)
        answer = summary.content
    return AnalyticsAnswer(question, sql, explanation, columns, rows, answer, usage, attempts, error,
                           int((time.perf_counter() - started) * 1000))
