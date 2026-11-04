"""LLM'in ürettiği SQL'i çalıştırmadan önce doğrular (text-to-SQL güvenliği, 1. katman).

Kurallar: tek bir ifade, yalnızca SELECT (UNION dahil), yalnızca izin verilen view'lar, tehlikeli fonksiyon yok
(OPENROWSET, xp_cmdshell...), satır limiti zorunlu (yoksa TOP 500 eklenir). 2. katman veritabanında:
sorgu yalnızca view'ları okuyabilen isbilir_analytics kullanıcısı adına çalışır (EXECUTE AS USER).
"""
from __future__ import annotations

import sqlglot
from sqlglot import exp

from analytics.schema import ALLOWED_VIEWS

MAX_ROWS = 500
FORBIDDEN_FUNCS = {"openrowset", "opendatasource", "openquery", "openxml", "xp_cmdshell", "sp_executesql"}
FORBIDDEN_NODES = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create, exp.Alter, exp.Command,
                   exp.Merge, exp.TruncateTable, exp.Into, exp.Grant, exp.Use, exp.Set)


class SqlRejected(ValueError):
    pass


def validate(sql: str) -> str:
    text = (sql or "").strip().rstrip(";").strip()
    if not text:
        raise SqlRejected("Boş sorgu.")
    try:
        statements = [s for s in sqlglot.parse(text, read="tsql") if s is not None]
    except sqlglot.errors.ParseError as exc:
        raise SqlRejected(f"SQL çözümlenemedi: {str(exc)[:200]}") from exc
    if len(statements) != 1:
        raise SqlRejected("Yalnızca tek bir sorguya izin verilir.")
    tree = statements[0]
    if not isinstance(tree, (exp.Select, exp.Union)):
        raise SqlRejected("Yalnızca SELECT sorgularına izin verilir.")
    for node in tree.walk():
        if isinstance(node, FORBIDDEN_NODES):
            raise SqlRejected(f"İzin verilmeyen ifade: {type(node).__name__}")
        if isinstance(node, (exp.Anonymous, exp.Func)):
            name = (node.name if isinstance(node, exp.Anonymous) else node.sql_name()).lower()
            if name in FORBIDDEN_FUNCS:
                raise SqlRejected(f"İzin verilmeyen fonksiyon: {name}")
    ctes = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        if name in ctes:
            continue
        if table.args.get("catalog") or (table.db and table.db.lower() != "dbo") or name not in ALLOWED_VIEWS:
            raise SqlRejected(f"Bu tabloya erişim yok: {table.sql(dialect='tsql')}. İzinli: {sorted(ALLOWED_VIEWS)}")
    if isinstance(tree, exp.Select) and not tree.args.get("limit") and not tree.args.get("top"):
        tree = tree.limit(MAX_ROWS)
    return tree.sql(dialect="tsql")
