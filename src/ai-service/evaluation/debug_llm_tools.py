"""Teşhis: agent'ı uvicorn olmadan doğrudan çalıştırır (hata ayıklama için)."""
import json
import sys

from agent.loop import run_agent
from evaluation.auth import token_for

msg = " ".join(sys.argv[1:]) or "E-204 hatası veriyor, basınç düşük. Olası nedenler ve kontrol adımları neler?"
r = run_agent(msg, [], "FieldTechnician", None, token_for("demo.teknisyen"), serial_no="X300-2025-000001")
print(json.dumps({"tools": r.tool_calls, "citations": r.citations, "usage": r.usage.__dict__, "steps": r.steps,
                  "warnings": r.warnings}, ensure_ascii=False, indent=1)[:3000])
print("\nCEVAP:\n" + r.answer)
