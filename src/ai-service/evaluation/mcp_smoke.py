"""MCP sunucusu kontrolü: gerçek bir MCP istemcisi gibi stdio'dan bağlanır, araçları listeler ve çağırır.

1. Teknisyen: 7 araç listelenir; get_machine ve search_manuals sonuç döndürür.
2. Bayi: başka bayinin makinesi "bulunamadı" döner (yetki .NET'te).
3. Telefon numarası içeren çıktı maskeli döner.

Çalıştırma: .venv/Scripts/python -m evaluation.mcp_smoke
"""
from __future__ import annotations

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from evaluation.auth import api, token_for


async def session_for(username: str):
    env = {**os.environ, "ISBILIR_TOKEN": token_for(username), "BACKEND_API_URL": os.getenv("API", "http://localhost:5090")}
    return StdioServerParameters(command=sys.executable, args=["-m", "mcp_server.server"], env=env)


async def call(params, name: str, args: dict) -> str:
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        res = await s.call_tool(name, args)
        return "".join(getattr(c, "text", "") for c in res.content)


async def main() -> int:
    ok_all = True

    def check(name, ok, info=""):
        nonlocal ok_all
        ok_all &= ok
        print(f"[{'OK' if ok else 'X '}] {name} {info}")

    tech = await session_for("demo.teknisyen")
    async with stdio_client(tech) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        tools = [t.name for t in (await s.list_tools()).tools]
        check("7 araç listelendi", len(tools) == 7, ", ".join(tools))
    out = await call(tech, "get_machine", {"serial_no": "X300-2025-000001"})
    check("teknisyen get_machine", "X300-2025-000001" in out, out[:120])
    check("çıktı maskeli (telefon/e-posta görünmüyor)", "@" not in out and "05" not in out.replace("2025", ""), "")
    out = await call(tech, "search_manuals", {"query": "E-204 hidrolik basınç düşüyor", "model_code": "X-300"})
    check("teknisyen search_manuals", "[S1]" in out, out[:100].replace("\n", " "))

    bayi = await session_for("demo.bayi")
    serial = "X300-2025-000001"
    if api("demo.bayi", os.getenv("API", "http://localhost:5090")).get(f"/api/machines/{serial}").status_code == 404:
        out = await call(bayi, "get_machine", {"serial_no": serial})
        check("bayi başka bayinin makinesini göremez", "bulunamadı" in out or "erişimi yok" in out, out[:100])
    else:
        print(f"[--] {serial} bu bayinin makinesi; yetki testi atlandı")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
