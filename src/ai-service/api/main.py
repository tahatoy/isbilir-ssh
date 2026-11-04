"""AI servisi: FastAPI uygulaması.

Bu servis kullanıcıyla doğrudan konuşmaz; yalnızca .NET backend çağırır. Backend kullanıcıyı
doğrular (Keycloak), yetki bilgisini (rol, bayi) istek gövdesinde gönderir ve isteği ortak bir
iç anahtarla (X-Internal-Key) imzalar.

C# karşılığı: Minimal API. @app.post(...) satırları MapPost(...) gibidir; Pydantic modelleri
(BaseModel) istek/yanıt DTO'larıdır ve doğrulamayı otomatik yapar.

Çalıştırma (src/ai-service klasöründen):
    .venv/Scripts/python -m uvicorn api.main:app --port 8000 --reload
Swagger arayüzü: http://localhost:8000/docs
"""
from __future__ import annotations

from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

from agent.loop import run_agent
from common.config import get_settings
from common.llm import LlmQuotaExceeded
from warranty.assess import assess_claim
from analytics.ask import ask as analytics_ask
from analytics.clusters import cluster_causes
from analytics.trends import detect_trends
from voice.report import build_report
from rag.answer import answer_question
from retrieval.search import MODES, search
from retrieval.similar_cases import find_similar_cases

app = FastAPI(title="İşbilir AI Servisi", version="0.5.0")

Role = Literal["CustomerRep", "FieldTechnician", "DealerTechnician", "WarrantySpecialist", "SshManager",
               "SystemAdmin"]


def verify_internal_key(x_internal_key: str | None = Header(default=None)) -> None:
    """Yalnızca backend'in çağırabilmesi için ortak anahtar kontrolü. Anahtar tanımlı değilse
    (yerel geliştirme) kontrol atlanır."""
    expected = get_settings().internal_api_key
    if expected and x_internal_key != expected:
        raise HTTPException(status_code=401, detail="Geçersiz iç servis anahtarı.")


class UserContext(BaseModel):
    user_id: str
    role: Role
    dealer_id: int | None = None
    department: str | None = None


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    user: UserContext
    top_k: int = Field(default=5, ge=1, le=20)
    mode: str = "hybrid_code"
    rerank: bool = False
    model_code: str | None = None


class AnswerRequest(SearchRequest):
    # Değerlendirmede (test seti) rerank MRR'ı 0.847 -> 0.956'ya çıkardı; ~650 ms ek süre, cevap
    # üretimi zaten birkaç saniye sürdüğü için cevap uç noktasında varsayılan açık.
    rerank: bool = True


class SimilarCasesRequest(BaseModel):
    symptom: str = Field(min_length=2, max_length=2000)
    user: UserContext
    model_code: str | None = None
    top_k: int = Field(default=5, ge=1, le=20)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse("/docs")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/rag/search", dependencies=[Depends(verify_internal_key)])
def rag_search(req: SearchRequest) -> dict:
    if req.mode not in MODES:
        raise HTTPException(400, f"Geçersiz mod. Geçerli modlar: {MODES}")
    result = search(req.query, req.user.role, top_k=req.top_k, mode=req.mode, rerank=req.rerank,
                    model_code=req.model_code)
    return {
        "model_code": result.model_code,
        "error_codes": result.error_codes,
        "latency_ms": result.latency_ms,
        "hits": [{"chunk_id": h.chunk_id, "source_path": h.source_path, "title": h.title,
                  "section_path": h.section_path, "error_code": h.error_code, "score": round(h.score, 5),
                  "ranks": h.ranks, "content": h.content} for h in result.hits],
    }


@app.post("/rag/answer", dependencies=[Depends(verify_internal_key)])
def rag_answer(req: AnswerRequest) -> dict:
    result = answer_question(req.query, req.user.role, top_k=req.top_k, mode=req.mode, rerank=req.rerank,
                             model_code=req.model_code)
    return {
        "answer": result.answer,
        "has_answer": result.has_answer,
        "citations": [c.__dict__ for c in result.citations],
        "warnings": result.warnings,
        "model_code": result.search.model_code,
        "error_codes": result.search.error_codes,
        "usage": result.usage.__dict__ if result.usage else None,
        "sources": [{"chunk_id": h.chunk_id, "section_path": h.section_path} for h in result.search.hits],
    }


@app.post("/cases/similar", dependencies=[Depends(verify_internal_key)])
def similar_cases(req: SimilarCasesRequest) -> dict:
    result = find_similar_cases(req.symptom, role=req.user.role, dealer_id=req.user.dealer_id,
                                model_code=req.model_code, top_k=req.top_k)
    return {
        "model_code": result.model_code,
        "error_codes": result.error_codes,
        "latency_ms": result.latency_ms,
        "cases": [c.__dict__ for c in result.cases],
        "causes": [c.__dict__ for c in result.causes],
        "degraded": result.degraded,
    }


# ---------------------------------------------------------------- Faz 3: agent ve garanti
class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AgentRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatTurn] = Field(default_factory=list, max_length=40)
    user: UserContext
    serial_no: str | None = None
    ticket_id: int | None = None


@app.post("/agent/chat", dependencies=[Depends(verify_internal_key)])
def agent_chat(req: AgentRequest, x_user_token: str | None = Header(default=None)) -> dict:
    """Teşhis asistanı. x-user-token: kullanıcının Keycloak token'ı; araçlar .NET API'sine bununla gider."""
    if not x_user_token:
        raise HTTPException(400, "x-user-token başlığı gerekli (araçlar kullanıcının yetkisiyle çalışır).")
    try:
        result = run_agent(req.message, [t.model_dump() for t in req.history], req.user.role, req.user.dealer_id,
                           x_user_token, serial_no=req.serial_no, ticket_id=req.ticket_id,
                           user_id=req.user.user_id, department=req.user.department)
    except LlmQuotaExceeded as exc:
        raise HTTPException(503, str(exc)) from exc
    return {
        "answer": result.answer,
        "citations": result.citations,
        "sources": result.sources,
        "tool_calls": result.tool_calls,
        "approvals": result.approvals,
        "usage": result.usage.__dict__,
        "steps": result.steps,
        "stopped_reason": result.stopped_reason,
        "warnings": result.warnings,
        "masked": result.masked,
        "trace_id": result.trace_id,
    }


class WarrantyClaimInput(BaseModel):
    claim_id: int
    serial_no: str
    model_code: str
    error_code: str | None = None
    symptom: str
    diagnosis: str | None = None
    action_taken: str | None = None
    parts: list[str] = Field(default_factory=list)
    service_date: str
    warranty_end: str


@app.post("/warranty/assess", dependencies=[Depends(verify_internal_key)])
def warranty_assess(claim: WarrantyClaimInput) -> dict:
    """Garanti kontrolünün LLM katmanı. Kesin kurallar .NET'te uygulanır; buraya yalnızca kuralları geçen
    talepler gelir. Dönen değer yalnızca öneridir."""
    try:
        result = assess_claim(claim.model_dump())
    except LlmQuotaExceeded as exc:
        raise HTTPException(503, str(exc)) from exc
    return {
        "suggestion": result.suggestion,
        "reasoning": result.reasoning,
        "misuse_indicators": result.misuse_indicators,
        "citations": result.citations,
        "usage": result.usage.__dict__,
        "warnings": result.warnings,
    }


# ---------------------------------------------------------------- Faz 5: sesli rapor ve yönetici analizi
class VoiceReportRequest(BaseModel):
    transcript: str | None = Field(default=None, max_length=8000)
    audio_b64: str | None = Field(default=None, max_length=14_000_000)   # ~10 MB ses
    mime_type: str = "audio/webm"
    serial_no: str | None = None


@app.post("/voice/report", dependencies=[Depends(verify_internal_key)])
def voice_report(req: VoiceReportRequest) -> dict:
    import base64
    audio = base64.b64decode(req.audio_b64) if req.audio_b64 else None
    try:
        r = build_report(req.transcript, audio, req.mime_type, req.serial_no)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except LlmQuotaExceeded as exc:
        raise HTTPException(503, str(exc)) from exc
    return {"transcript": r.transcript, "form": r.form, "usage": r.usage.__dict__, "stt_provider": r.stt_provider,
            "warnings": r.warnings, "masked": r.masked}


class AnalyticsRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


@app.post("/analytics/ask", dependencies=[Depends(verify_internal_key)])
def analytics_question(req: AnalyticsRequest) -> dict:
    try:
        r = analytics_ask(req.question)
    except LlmQuotaExceeded as exc:
        raise HTTPException(503, str(exc)) from exc
    return {"question": r.question, "sql": r.sql, "explanation": r.explanation, "columns": r.columns,
            "rows": r.rows[:200], "row_count": len(r.rows), "answer": r.answer, "error": r.error,
            "attempts": r.attempts, "usage": r.usage.__dict__, "latency_ms": r.latency_ms}


@app.get("/analytics/trends", dependencies=[Depends(verify_internal_key)])
def analytics_trends(months: int = 8) -> dict:
    return {"alerts": [a.__dict__ for a in detect_trends(months=months)]}


@app.get("/analytics/clusters", dependencies=[Depends(verify_internal_key)])
def analytics_clusters(months: int = 12) -> dict:
    return {"clusters": [c.__dict__ for c in cluster_causes(months=months)[:25]]}
