"""Görev 6.3: İşbilir SSH araçlarını MCP (Model Context Protocol) sunucusu olarak açar.

Claude Desktop, VS Code ya da herhangi bir MCP istemcisi teşhis asistanının araçlarını kullanabilir:
makine bilgisi, servis geçmişi, kılavuz araması, benzer vakalar, parça stoku ve onaya giden taslaklar.

Güvenlik, web asistanıyla aynı kurallara bağlıdır:
- Her çağrı .NET API'sine KULLANICININ token'ıyla gider (ISBILIR_TOKEN); bayi kullanıcısı başka bayiyi göremez.
- Yazma araçları işlem yapmaz, yalnızca onay talebi açar (dört göz ilkesi .NET'te).
- Araç çıktıları istemciye dönmeden önce KVKK maskelemesinden geçer (TCKN, IBAN, telefon, e-posta, adres):
  dış bir LLM'e kişisel veri gitmez.

Kurulum (yerel geliştirme):
  .venv/Scripts/pip install "mcp>=2.3,<3"
  Claude Desktop claude_desktop_config.json:
    "isbilir-ssh": {"command": "<repo>/src/ai-service/.venv/Scripts/python.exe",
                    "args": ["-m", "mcp_server.server"], "cwd": "<repo>/src/ai-service",
                    "env": {"ISBILIR_TOKEN": "<scripts/get-token.ps1 çıktısı>"}}
"""
from __future__ import annotations

import os

from mcp.server.mcpserver import MCPServer   # mcp 2.x (1.x adı: FastMCP)

from agent.backend_client import BackendClient
from agent.tools import ToolContext, run_tool
from privacy.pii import PiiMasker

mcp = MCPServer("isbilir-ssh", instructions=(
    "Anadolu Makina satış sonrası hizmetler araçları. Makine seri numaraları X300-2025-000001 biçimindedir. "
    "Kılavuz bilgisini kullanırken [S#] kaynak numaralarını belirt. Sipariş ve müşteri yanıtı araçları yalnızca "
    "onay talebi açar; işlem yetkili kişi onaylayınca yapılır."))

_ctx: ToolContext | None = None


def _context() -> ToolContext:
    """Token'daki kullanıcının rolü ve bayisi /api/me'den bir kez okunur; yetki .NET'te kalır."""
    global _ctx
    if _ctx is None:
        token = os.getenv("ISBILIR_TOKEN")
        if not token:
            raise RuntimeError("ISBILIR_TOKEN tanımlı değil (scripts/get-token.ps1 ile alın).")
        backend = BackendClient(token)
        me = backend._get("/api/me")
        _ctx = ToolContext(role=me["role"], dealer_id=me.get("dealerId"), backend=backend)
    return _ctx


def _call(name: str, args: dict) -> str:
    ctx = _context()
    ctx.sources.clear()
    output = run_tool(name, {k: v for k, v in args.items() if v not in (None, "")}, ctx)
    return PiiMasker().mask(output) or ""


@mcp.tool()
def get_machine(serial_no: str) -> str:
    """Seri numarasına göre makine bilgisi: model, müşteri, satış tarihi, üretim partisi, garanti durumu."""
    return _call("get_machine", {"serial_no": serial_no})


@mcp.tool()
def get_service_history(serial_no: str, take: int = 10) -> str:
    """Makinenin geçmiş servis kayıtları (yeniden eskiye): belirti, teşhis, yapılan işlem, parçalar."""
    return _call("get_service_history", {"serial_no": serial_no, "take": take})


@mcp.tool()
def search_manuals(query: str, model_code: str | None = None) -> str:
    """Servis kılavuzları, teknik bültenler ve garanti dokümanlarında hibrit arama (rolün görebildikleri)."""
    return _call("search_manuals", {"query": query, "model_code": model_code})


@mcp.tool()
def find_similar_cases(symptom: str, model_code: str | None = None) -> str:
    """Kapanmış benzer arıza vakaları ve en sık konan teşhisler."""
    return _call("find_similar_cases", {"symptom": symptom, "model_code": model_code})


@mcp.tool()
def check_part_stock(part_no: str | None = None, model_code: str | None = None, query: str | None = None) -> str:
    """Parça fiyatı, stoku ve uyumlu modeller; parça no bilinmiyorsa model ve kelimeyle arar."""
    return _call("check_part_stock", {"part_no": part_no, "model_code": model_code, "query": query})


@mcp.tool()
def draft_part_order(serial_no: str, items: list[dict], reason: str) -> str:
    """Yedek parça siparişi TASLAĞI: sipariş verilmez, yetkili onayına gönderilir. items: [{part_no, qty}]."""
    return _call("draft_part_order", {"serial_no": serial_no, "items": items, "reason": reason})


@mcp.tool()
def draft_customer_reply(message: str, ticket_id: int | None = None, serial_no: str | None = None) -> str:
    """Müşteriye gidecek yanıtın TASLAĞI: gönderilmez, onaya gider."""
    return _call("draft_customer_reply", {"message": message, "ticket_id": ticket_id, "serial_no": serial_no})


if __name__ == "__main__":
    mcp.run()   # stdio
