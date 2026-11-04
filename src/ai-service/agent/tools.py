"""Agent araçları: tanımlar (LLM'e gösterilen şema) ve çalıştırıcılar.

İki tür araç var:
  Okuma araçları  : bilgi getirir (makine, geçmiş, kılavuz, benzer vaka, parça stoğu).
  Yazma araçları  : İŞLEMİ YAPMAZ. .NET'te bir onay talebi (ApprovalRequest) açar; işlemi bir insan
                    onaylayınca .NET gerçekleştirir. LLM'in tek başına sipariş vermesi ya da müşteriye
                    mesaj göndermesi mümkün değildir (prompt injection'a karşı en güçlü savunma budur).

Araç çıktıları LLM'e metin olarak döner ve "veri" olarak işaretlenir; içlerindeki talimatlar uygulanmaz.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

from agent.backend_client import BackendClient, BackendError
from common.config import get_settings
from common.llm import ChatUsage
from common.pricing import cost_usd
from retrieval.search import search
from retrieval.similar_cases import find_similar_cases

MAX_TOOL_OUTPUT_CHARS = 6000


def _fn(name: str, description: str, properties: dict, required: list[str]) -> dict:
    parameters: dict = {"type": "object", "properties": properties}
    if required:   # boş "required" listesi bazı sağlayıcılarda şema hatası verir
        parameters["required"] = required
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


TOOL_SPECS = [
    _fn("get_machine", "Seri numarasına göre makine bilgisi: model, müşteri, satış tarihi, üretim partisi, garanti durumu.",
        {"serial_no": {"type": "string", "description": "Örn. X300-2025-000001"}}, ["serial_no"]),
    _fn("get_service_history", "Makinenin geçmiş servis kayıtları (en yeniden eskiye): belirti, teşhis, işlem, parçalar.",
        {"serial_no": {"type": "string"}, "take": {"type": "integer", "description": "Kayıt sayısı (1-20)"}},
        ["serial_no"]),
    _fn("search_manuals", "Servis kılavuzları, teknik bültenler ve garanti/prosedür dokümanlarında arama. "
        "Cevabında kullandığın bilgiyi bu aracın döndürdüğü [S#] numaralarıyla kaynak göster.",
        {"query": {"type": "string", "description": "Aranacak belirti, hata kodu ya da konu"},
         "model_code": {"type": "string", "description": "Biliniyorsa model kodu, örn. X-300"}}, ["query"]),
    _fn("find_similar_cases", "Geçmişte kapanmış benzer arıza vakaları ve en sık konan teşhisler (teşhis dağılımı).",
        {"symptom": {"type": "string", "description": "Belirti ve varsa hata kodu"},
         "model_code": {"type": "string"}}, ["symptom"]),
    _fn("check_part_stock", "Parça numarasına göre fiyat, stok ve uyumlu modeller. Parça numarası bilinmiyorsa "
        "model_code ve query ile arama yapar.",
        {"part_no": {"type": "string", "description": "Örn. HP-3001"},
         "model_code": {"type": "string"}, "query": {"type": "string", "description": "Parça adında geçen kelime"}},
        []),
    _fn("draft_part_order", "Yedek parça siparişi TASLAĞI oluşturur. Sipariş verilmez; yetkili bir kişinin onayına "
        "gönderilir. Yalnızca kullanıcı sipariş istediğinde ya da açıkça gerektiğinde kullan.",
        {"serial_no": {"type": "string"},
         "items": {"type": "array", "items": {"type": "object", "properties": {
             "part_no": {"type": "string"}, "qty": {"type": "integer"}}, "required": ["part_no", "qty"]}},
         "reason": {"type": "string", "description": "Sipariş gerekçesi (teşhis)"}}, ["serial_no", "items", "reason"]),
    _fn("draft_customer_reply", "Müşteriye gidecek yanıtın TASLAĞINI oluşturur. Mesaj gönderilmez; onaya gider.",
        {"ticket_id": {"type": "integer"}, "serial_no": {"type": "string"},
         "message": {"type": "string", "description": "Müşteriye gidecek nazik, net Türkçe metin"}}, ["message"]),
]
WRITE_TOOLS = {"draft_part_order", "draft_customer_reply"}


@dataclass
class Source:
    ref: str              # "S1", "S2" ...
    chunk_id: int
    source_path: str
    title: str
    section_path: str


@dataclass
class ToolLog:
    name: str
    arguments: dict
    ok: bool
    summary: str
    latency_ms: int


@dataclass
class ToolContext:
    """Bir agent çalıştırması boyunca araçların paylaştığı durum."""
    role: str
    dealer_id: int | None
    backend: BackendClient
    sources: list[Source] = field(default_factory=list)
    logs: list[ToolLog] = field(default_factory=list)
    approvals: list[dict] = field(default_factory=list)
    extra_usage: list[ChatUsage] = field(default_factory=list)   # araçların kendi LLM çağrıları (rerank)

    def add_source(self, hit) -> str:
        for s in self.sources:
            if s.chunk_id == hit.chunk_id:
                return s.ref
        ref = f"S{len(self.sources) + 1}"
        self.sources.append(Source(ref, hit.chunk_id, hit.source_path, hit.title, hit.section_path))
        return ref


def _dump(data) -> str:
    text = json.dumps(data, ensure_ascii=False, default=str)
    return text if len(text) <= MAX_TOOL_OUTPUT_CHARS else text[:MAX_TOOL_OUTPUT_CHARS] + " ...(kısaltıldı)"


def run_tool(name: str, args: dict, ctx: ToolContext) -> str:
    """Aracı çalıştırır, sonucu LLM'e verilecek metin olarak döndürür. Hata da metin olarak döner:
    agent hatayı görüp başka bir yol deneyebilir (ör. seri no yanlışsa kullanıcıya sorar)."""
    started = time.perf_counter()
    ok, summary = True, ""
    try:
        output, summary = _execute(name, args, ctx)
    except BackendError as exc:
        ok, output, summary = False, f"HATA: {exc}", f"hata {exc.status}"
    except Exception as exc:  # araç hatası agent'ı düşürmesin
        ok, output, summary = False, f"HATA: {type(exc).__name__}: {exc}", "hata"
    ctx.logs.append(ToolLog(name, args, ok, summary, int((time.perf_counter() - started) * 1000)))
    return output


def _execute(name: str, args: dict, ctx: ToolContext) -> tuple[str, str]:
    if name == "get_machine":
        data = ctx.backend.get_machine(args["serial_no"].strip().upper())
        return (_dump(data), "bulundu") if data else ("Makine bulunamadı ya da bu kullanıcının erişimi yok.", "bulunamadı")

    if name == "get_service_history":
        take = max(1, min(int(args.get("take") or 10), 20))
        data = ctx.backend.get_service_history(args["serial_no"].strip().upper(), take)
        if data is None:
            return "Makine bulunamadı ya da bu kullanıcının erişimi yok.", "bulunamadı"
        return _dump(data), f"{len(data)} kayıt"

    if name == "search_manuals":
        # Rerank Gemini ile yapılır; yerel modda (ollama) maliyet olmasın diye kapalı.
        use_rerank = get_settings().llm_provider == "gemini"
        result = search(args["query"], ctx.role, top_k=5, mode="hybrid_code", rerank=use_rerank,
                        model_code=args.get("model_code") or None)
        if result.rerank_usage is not None:
            u = result.rerank_usage
            ctx.extra_usage.append(ChatUsage(model=u.model, provider="gemini", input_tokens=u.input_tokens,
                                             output_tokens=u.output_tokens, latency_ms=u.latency_ms,
                                             cost_usd=cost_usd(u.model, u.input_tokens, u.output_tokens)))
        if not result.hits:
            return "Erişilebilir dokümanlarda ilgili bölüm bulunamadı.", "0 sonuç"
        blocks = []
        for hit in result.hits:
            ref = ctx.add_source(hit)
            blocks.append(f"[{ref}] {hit.title} > {hit.section_path}\n{hit.content}")
        return "<kaynaklar>\n" + "\n\n".join(blocks) + "\n</kaynaklar>", f"{len(result.hits)} bölüm"

    if name == "find_similar_cases":
        result = find_similar_cases(args["symptom"], role=ctx.role, dealer_id=ctx.dealer_id,
                                    model_code=args.get("model_code") or None, top_k=5)
        data = {"teşhis_dağılımı": [c.__dict__ for c in result.causes],
                "vakalar": [{k: v for k, v in c.__dict__.items() if k != "symptom"} for c in result.cases],
                "not": "anlamsal arama yapılamadı, kod ve tarihe göre" if result.degraded else None}
        return _dump(data), f"{len(result.cases)} vaka"

    if name == "check_part_stock":
        if args.get("part_no"):
            data = ctx.backend.get_part(args["part_no"].strip().upper())
            return (_dump(data), "bulundu") if data else ("Parça bulunamadı.", "bulunamadı")
        data = ctx.backend.search_parts(args.get("model_code"), args.get("query"))
        return _dump((data or [])[:15]), f"{len(data or [])} parça"

    if name == "draft_part_order":
        items = [{"partNo": str(i["part_no"]).upper(), "qty": int(i["qty"])} for i in args.get("items", [])]
        if not items:
            return "HATA: en az bir parça gerekli.", "geçersiz"
        approval = ctx.backend.create_approval(
            "PartOrder", f"{args['serial_no']} için parça siparişi: " + ", ".join(f"{i['qty']}x {i['partNo']}" for i in items),
            {"serialNo": args["serial_no"].upper(), "items": items, "reason": args.get("reason", "")})
        ctx.approvals.append(approval)
        return (f"Onay talebi oluşturuldu (#{approval.get('id')}). Sipariş henüz VERİLMEDİ; yetkili onayı bekleniyor.",
                f"onay #{approval.get('id')}")

    if name == "draft_customer_reply":
        approval = ctx.backend.create_approval(
            "CustomerReply", "Müşteri yanıtı taslağı" + (f" (talep #{args['ticket_id']})" if args.get("ticket_id") else ""),
            {"ticketId": args.get("ticket_id"), "serialNo": args.get("serial_no"), "message": args["message"]})
        ctx.approvals.append(approval)
        return (f"Yanıt taslağı onaya gönderildi (#{approval.get('id')}). Müşteriye henüz GÖNDERİLMEDİ.",
                f"onay #{approval.get('id')}")

    return f"HATA: bilinmeyen araç {name}", "bilinmeyen araç"
