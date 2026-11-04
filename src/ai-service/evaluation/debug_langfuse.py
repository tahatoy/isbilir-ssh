"""Teşhis: Langfuse'a OTLP ile örnek iz gönderir ve yanıtı ham haliyle gösterir."""
import httpx

from common.config import get_settings
from common.tracing import Trace, _config, now

get_settings()
host, pk, sk = _config()
t = Trace("debug.trace", user_id="debug", tags=["debug", "FieldTechnician"], metadata={"department": "Test"}, input="merhaba")
s = now(); t.generation("llm.debug", "gemini-3.5-flash-lite", "in", "out", s, now(), 10, 5, 0.0001)
t.span("tool.get_machine", {"serial_no": "X"}, "bulundu", s, now())
t.finish(output="ok")
import time; time.sleep(3)
from common.tracing import _send
payload_ok = True
with httpx.Client(transport=httpx.HTTPTransport(local_address="0.0.0.0"), timeout=10) as c:
    r = c.post(f"{host}/api/public/otel/v1/traces", auth=(pk, sk), headers={"x-langfuse-ingestion-version": "4"},
               json={"resourceSpans": []})
    print("otel endpoint", r.status_code, r.text[:300])
print("trace id", t.id)
