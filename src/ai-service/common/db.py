"""SQL Server bağlantısı (pyodbc).

C# karşılığı: SqlConnection + using bloğu. Python'daki "with" ifadesi C#'taki "using" gibidir:
blok bitince bağlantı otomatik kapanır.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import pyodbc

from common.config import get_settings


@contextmanager
def connect(autocommit: bool = False) -> Iterator[pyodbc.Connection]:
    conn = pyodbc.connect(get_settings().sql_connection_string, autocommit=autocommit, timeout=10)
    # Sorgu zaman aşımı (sn). Kilitlenen ya da çok yavaş bir sorgu sonsuza kadar beklemesin,
    # hata versin. C#'taki SqlCommand.CommandTimeout karşılığı.
    conn.timeout = 30
    try:
        yield conn
        if not autocommit:
            conn.commit()
    except Exception:
        if not autocommit:
            conn.rollback()
        raise
    finally:
        conn.close()


def rows_as_dicts(cursor: pyodbc.Cursor) -> list[dict]:
    """Sorgu sonucunu kolon adı -> değer sözlüklerine çevirir (Dapper'ın dynamic sonucu gibi)."""
    columns = [c[0] for c in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def vector_literal(vector: list[float]) -> str:
    """SQL Server'ın VECTOR tipine CAST edilebilen JSON dizi metni: '[0.1, 0.2, ...]'."""
    return "[" + ",".join(f"{v:.7f}" for v in vector) + "]"
