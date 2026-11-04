"""Görev 2.2: Markdown dokümanlarını başlıklara göre anlamlı parçalara (chunk) böler.

Kurallar:
  1. Dosyanın başındaki YAML bilgi bloğu (front matter) okunur: başlık, tür, model, roller.
  2. Kısa dokümanlar (bültenler gibi) bölünmez, tek parça olarak kalır.
  3. Uzun dokümanlar başlıklara göre bölünür. En küçük birim bir "yaprak bölüm"dür:
     bir ### bölümü ya da altında ### olmayan bir ## bölümü.
  4. Çok kısa bölümler bir öncekiyle birleştirilir (tek başına anlamsız kalmasın diye).
  5. Çok uzun bölümler paragraf sınırlarından bölünür.
  6. "### E-204: ..." gibi başlıklardan hata kodu çıkarılır.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# Yaklaşık token hesabı: Türkçe metinde ortalama ~4 karakter = 1 token.
# Kesin değer gerekmiyor; parça boyutlarını dengelemek için yeterli.
CHARS_PER_TOKEN = 4
SMALL_DOC_TOKENS = 700      # Bundan kısa dokümanlar bölünmez
MIN_CHUNK_TOKENS = 60       # Bundan kısa bölümler bir öncekiyle birleşir
MAX_CHUNK_TOKENS = 900      # Bundan uzun bölümler paragraflardan bölünür

HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
ERROR_CODE = re.compile(r"\b([A-Z]-\d{3})\b")
FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)


@dataclass
class Chunk:
    chunk_index: int
    section_path: str
    error_code: str | None
    content: str
    token_count: int


@dataclass
class ParsedDocument:
    source_path: str            # data/docs'a göre göreli yol, "/" ile
    title: str
    doc_type: str
    model_code: str | None
    version: str
    allowed_roles: list[str]
    content_hash: str
    chunks: list[Chunk] = field(default_factory=list)


@dataclass
class _Section:
    """Ara yapı: başlık yoluyla birlikte bir metin bloğu."""
    path: list[str]
    text: str


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // CHARS_PER_TOKEN)


def _split_front_matter(raw: str) -> tuple[dict, str]:
    match = FRONT_MATTER.match(raw)
    if not match:
        raise ValueError("Dosyanın başında YAML bilgi bloğu (--- ... ---) yok.")
    return yaml.safe_load(match.group(1)), raw[match.end():]


def _sections(body: str, title: str) -> list[_Section]:
    """Metni başlıklara göre bloklara ayırır. Her blok, bağlı olduğu başlık yolunu bilir."""
    sections: list[_Section] = []
    path: list[str] = []          # [## başlığı, ### başlığı]
    buffer: list[str] = []

    def flush() -> None:
        text = "\n".join(buffer).strip()
        if text:
            sections.append(_Section([title, *path], text))
        buffer.clear()

    for line in body.splitlines():
        match = HEADING.match(line)
        if not match:
            buffer.append(line)
            continue
        level, heading = len(match.group(1)), match.group(2)
        if level == 1:                 # Belge başlığı: zaten "title" olarak biliniyor
            flush()
            path = []
            continue
        flush()
        if level == 2:
            path = [heading]
        else:                          # level 3
            path = path[:1] + [heading]
        buffer.append(line)            # Başlık parçanın içinde de kalsın: model bağlamı görsün
    flush()
    return sections


def _merge_small(sections: list[_Section]) -> list[_Section]:
    """Çok kısa bölümleri bir öncekine ekler (aynı ## başlığı altındaysa)."""
    merged: list[_Section] = []
    for s in sections:
        prev = merged[-1] if merged else None
        same_parent = prev is not None and prev.path[:2] == s.path[:2]
        if prev and same_parent and estimate_tokens(s.text) < MIN_CHUNK_TOKENS:
            prev.text += "\n\n" + s.text
        else:
            merged.append(_Section(list(s.path), s.text))
    return merged


def _split_large(section: _Section) -> list[_Section]:
    """Çok uzun bir bölümü paragraf sınırlarından, sınırı aşmayacak parçalara böler."""
    if estimate_tokens(section.text) <= MAX_CHUNK_TOKENS:
        return [section]
    parts, current = [], ""
    for paragraph in re.split(r"\n\s*\n", section.text):
        candidate = f"{current}\n\n{paragraph}" if current else paragraph
        if current and estimate_tokens(candidate) > MAX_CHUNK_TOKENS:
            parts.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        parts.append(current)
    total = len(parts)
    return [_Section(section.path[:-1] + [f"{section.path[-1]} (bölüm {i}/{total})"], text)
            for i, text in enumerate(parts, start=1)]


def chunk_document(path: Path, docs_root: Path) -> ParsedDocument:
    raw = path.read_text(encoding="utf-8")
    meta, body = _split_front_matter(raw)
    title = meta["title"]

    doc = ParsedDocument(
        source_path=path.relative_to(docs_root).as_posix(),
        title=title,
        doc_type=meta["doc_type"],
        model_code=meta.get("model"),
        version=str(meta.get("version", "1.0")),
        allowed_roles=list(meta.get("allowed_roles", [])),
        # Özet, bilgi bloğu dahil tüm dosyadan: roller değişirse de yeniden yükleme gerekir.
        content_hash=hashlib.sha256(raw.encode("utf-8")).hexdigest(),
    )

    body = body.strip()
    if estimate_tokens(body) <= SMALL_DOC_TOKENS:
        sections = [_Section([title], body)]
    else:
        sections = []
        for s in _merge_small(_sections(body, title)):
            sections.extend(_split_large(s))

    for index, s in enumerate(sections):
        # Hata kodu yalnızca ### başlığından alınır; gövdede geçen başka kodlar parçanın kodu sayılmaz.
        leaf_heading = s.path[-1] if len(s.path) == 3 else ""
        code_match = ERROR_CODE.search(leaf_heading)
        doc.chunks.append(Chunk(
            chunk_index=index,
            section_path=" > ".join(s.path),
            error_code=code_match.group(1) if code_match else None,
            content=s.text,
            token_count=estimate_tokens(s.text),
        ))
    return doc


def load_documents(docs_root: Path) -> list[ParsedDocument]:
    return [chunk_document(p, docs_root) for p in sorted(docs_root.rglob("*.md"))]
