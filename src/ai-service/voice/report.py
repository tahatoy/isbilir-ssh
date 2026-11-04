"""Görev 5.1: Sesli servis raporu.

Teknisyen işi bitirince telefonuna konuşur ("X-300, E-204, pompa contası aşınmıştı, HP-3001 değiştirdim, iki saat
sürdü"). Ses yazıya dökülür, ardından LLM yazıyı servis formuna (structured output) çevirir. Form KAYDEDİLMEZ:
teknisyen ekranda kontrol edip onaylayınca .NET kaydeder.

Yazıya dökme (STT_PROVIDER):
  gemini  (varsayılan): Gemini'nin ses anlama özelliği, ek kurulum yok
  whisper           : yerel faster-whisper (pip install faster-whisper), ses bilgisayardan çıkmaz
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import time
from dataclasses import dataclass, field

from common.config import get_settings
from common.llm import ChatUsage, get_chat_model
from common.pricing import cost_usd
from privacy.pii import MASK_NOTE, PiiMasker

FORM_SYSTEM = f"""Sen bir servis raporu asistanısın. Teknisyenin sesli notunun yazıya dökülmüş halinden servis formu çıkar.
Yalnızca notta söyleneni yaz, uydurma; söylenmeyen alanı null bırak. {MASK_NOTE}
Alanlar:
  serial_no: makine seri no (ör. X300-2025-000001) | null
  error_code: hata kodu (ör. E-204) | null
  symptom: müşterinin şikayeti / belirti (kısa)
  diagnosis: kök neden (teşhis), kısa cümle
  action_taken: yapılan işlem
  parts: [{{"part_no": "HP-3001", "qty": 1}}] değişen parçalar (parça no söylenmediyse adıyla: {{"name": "...", "qty": 1}})
  duration_min: işin süresi dakika olarak | null ("iki saat" = 120)
  first_time_fix: arıza ilk ziyarette çözüldü mü (true/false) | null
  follow_up: tekrar ziyaret / parça bekleniyor gibi notlar | null
Yanıt yalnızca JSON."""


@dataclass
class VoiceReport:
    transcript: str
    form: dict
    usage: ChatUsage
    stt_provider: str
    warnings: list[str] = field(default_factory=list)
    masked: dict[str, int] = field(default_factory=dict)


def transcribe(audio: bytes, mime_type: str) -> tuple[str, ChatUsage]:
    provider = (os.getenv("STT_PROVIDER") or "gemini").lower()
    started = time.perf_counter()
    if provider == "whisper":
        from faster_whisper import WhisperModel   # isteğe bağlı bağımlılık
        with tempfile.NamedTemporaryFile(suffix="." + mime_type.split("/")[-1].split(";")[0], delete=False) as f:
            f.write(audio)
        model = WhisperModel(os.getenv("WHISPER_MODEL") or "small", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(f.name, language="tr")
        text = " ".join(s.text.strip() for s in segments)
        return text, ChatUsage(model="faster-whisper", provider="whisper",
                               latency_ms=int((time.perf_counter() - started) * 1000))

    from google.genai import types
    from common.gemini import get_gemini
    g = get_gemini()
    model = get_settings().gemini_model
    response = g._client.models.generate_content(model=model, contents=[
        types.Part.from_bytes(data=audio, mime_type=mime_type.split(";")[0]),
        "Bu Türkçe ses kaydını kelimesi kelimesine yazıya dök. Seri numaralarını (ör. X300-2025-000001), hata "
        "kodlarını (ör. E-204) ve parça numaralarını (ör. HP-3001) standart biçimde yaz. Yalnızca metni döndür."])
    meta = response.usage_metadata
    inp, out = getattr(meta, "prompt_token_count", 0) or 0, getattr(meta, "candidates_token_count", 0) or 0
    return (response.text or "").strip(), ChatUsage(model=model, provider="gemini", input_tokens=inp, output_tokens=out,
                                                    latency_ms=int((time.perf_counter() - started) * 1000),
                                                    cost_usd=cost_usd(model, inp, out))


def build_report(transcript: str | None = None, audio: bytes | None = None, mime_type: str = "audio/webm",
                 serial_hint: str | None = None) -> VoiceReport:
    chat = get_chat_model()
    usage = ChatUsage(model=chat.model, provider=chat.provider)
    stt = "text"
    if audio:
        transcript, stt_usage = transcribe(audio, mime_type)
        usage.add(stt_usage)
        stt = stt_usage.provider
    if not transcript:
        raise ValueError("Ses kaydı ya da metin gerekli.")

    masker = PiiMasker()
    hint = f"\n(Teknisyen ekranında seçili makine: {serial_hint})" if serial_hint else ""
    result = chat.chat([{"role": "system", "content": FORM_SYSTEM},
                        {"role": "user", "content": f"<not>\n{masker.mask(transcript)}\n</not>{hint}"}],
                       temperature=0.0, json_mode=True)
    usage.add(result.usage)
    warnings: list[str] = []
    try:
        text = result.content.strip()
        if text.startswith("```"):
            text = text.strip("`").removeprefix("json").strip()
        form = json.loads(text)
    except json.JSONDecodeError:
        form, warnings = {}, ["Form çıkarılamadı; alanları elle doldurun."]

    for key in ("symptom", "diagnosis", "action_taken", "follow_up"):
        if isinstance(form.get(key), str):
            form[key] = masker.unmask(form[key])
    parts = []
    for p in form.get("parts") or []:
        if isinstance(p, dict):
            pn = str(p.get("part_no") or "").upper().strip() or None
            if pn and not re.fullmatch(r"[A-Z]{2}-\d{4}", pn):
                warnings.append(f"Parça numarası biçimi geçersiz: {pn}")
                pn = None
            parts.append({"part_no": pn, "name": p.get("name"), "qty": int(p.get("qty") or 1)})
    form["parts"] = parts
    if serial_hint and not form.get("serial_no"):
        form["serial_no"] = serial_hint
    return VoiceReport(transcript, form, usage, stt, warnings, masker.found)
