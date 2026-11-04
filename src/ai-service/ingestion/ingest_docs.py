"""Görev 2.3: Dokümanları veritabanına yükler ve parçaları embed eder.

Adımlar:
  1. data/docs altındaki her dosya parçalanır (chunker.py).
  2. ContentHash veritabanındakiyle aynıysa dosya atlanır (değişmemiş, tekrar embed etmeye gerek yok).
  3. Değişen ya da yeni dosyanın eski kaydı silinir (parçalar ve roller Cascade ile gider), yenisi yazılır.
  4. Diskten silinmiş dokümanlar veritabanından da silinir.
  5. Embedding'i boş olan tüm parçalar embed edilir. Embedding ayrı adımda olduğu için
     yarıda kalan bir yükleme tekrar çalıştırıldığında sadece eksikleri tamamlar.

Kullanım (src/ai-service klasöründen):
    .venv/Scripts/python -m ingestion.ingest_docs
    .venv/Scripts/python -m ingestion.ingest_docs --force    # hepsini yeniden yükle ve embed et
"""
from __future__ import annotations

import argparse
import time
from datetime import datetime, timezone

from common.config import DOCS_ROOT, get_settings
from common.db import connect, vector_literal
from common.gemini import DailyQuotaExceeded, get_gemini
from ingestion.chunker import ParsedDocument, load_documents


def embedding_text(section_path: str, content: str) -> str:
    """Embed edilen metin: başlık yolu + içerik.
    Başlık yolu, parçanın içinde geçmeyen bağlamı (hangi makina, hangi bölüm) vektöre katar."""
    return f"{section_path}\n\n{content}"


def _insert_document(cur, doc: ParsedDocument) -> int:
    cur.execute(
        """
        INSERT INTO Documents (SourcePath, Title, DocType, ModelCode, Version, ContentHash, IngestedAt)
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        doc.source_path, doc.title, doc.doc_type, doc.model_code, doc.version, doc.content_hash,
        datetime.now(timezone.utc).replace(tzinfo=None),
    )
    document_id = cur.fetchval()
    cur.executemany("INSERT INTO DocumentAllowedRoles (DocumentId, Role) VALUES (?, ?)",
                    [(document_id, role) for role in doc.allowed_roles])
    cur.executemany(
        """
        INSERT INTO DocumentChunks (DocumentId, ChunkIndex, SectionPath, ErrorCode, Content, TokenCount)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [(document_id, c.chunk_index, c.section_path, c.error_code, c.content, c.token_count)
         for c in doc.chunks],
    )
    return document_id


def sync_documents(force: bool) -> None:
    docs = load_documents(DOCS_ROOT)
    on_disk = {d.source_path for d in docs}

    with connect() as conn:
        cur = conn.cursor()
        existing = {row.SourcePath: (row.Id, row.ContentHash)
                    for row in cur.execute("SELECT Id, SourcePath, ContentHash FROM Documents").fetchall()}

        added = updated = skipped = 0
        for doc in docs:
            current = existing.get(doc.source_path)
            if current and current[1] == doc.content_hash and not force:
                skipped += 1
                continue
            if current:
                cur.execute("DELETE FROM Documents WHERE Id = ?", current[0])   # Cascade: parçalar ve roller
                updated += 1
            else:
                added += 1
            _insert_document(cur, doc)

        removed = [(doc_id,) for path, (doc_id, _) in existing.items() if path not in on_disk]
        if removed:
            cur.executemany("DELETE FROM Documents WHERE Id = ?", removed)

    print(f"Dokümanlar: {added} yeni, {updated} güncellendi, {skipped} değişmedi, {len(removed)} silindi.")


def embed_missing(batch_size: int = 50) -> None:
    gemini = get_gemini()
    dim = get_settings().embedding_dim
    with connect() as conn:
        cur = conn.cursor()
        rows = cur.execute(
            "SELECT Id, SectionPath, Content FROM DocumentChunks WHERE Embedding IS NULL ORDER BY Id").fetchall()

    if not rows:
        print("Embedding'i eksik parça yok.")
        return

    print(f"{len(rows)} parça embed edilecek ({gemini.embedding_model}, {dim} boyut)...")
    started = time.perf_counter()
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        vectors = gemini.embed([embedding_text(r.SectionPath, r.Content) for r in batch], "RETRIEVAL_DOCUMENT")
        # Her parti kendi transaction'ında: yarıda kesilirse yapılan kısım kaybolmaz.
        with connect() as conn:
            conn.cursor().executemany(
                f"UPDATE DocumentChunks SET Embedding = CAST(CAST(? AS NVARCHAR(MAX)) AS VECTOR({dim})) WHERE Id = ?",
                [(vector_literal(v), r.Id) for v, r in zip(vectors, batch)])
        print(f"  {min(i + batch_size, len(rows))}/{len(rows)}")
    print(f"Tamamlandı ({time.perf_counter() - started:.1f} sn).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dokümanları yükler ve embed eder.")
    parser.add_argument("--force", action="store_true", help="Değişmemiş dokümanları da yeniden yükle.")
    args = parser.parse_args()
    sync_documents(args.force)
    try:
        embed_missing()
    except DailyQuotaExceeded as exc:
        raise SystemExit(f"\n{exc}")


if __name__ == "__main__":
    main()
