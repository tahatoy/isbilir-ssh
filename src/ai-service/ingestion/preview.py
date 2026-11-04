"""Parçalama sonucunu veritabanına yazmadan gösterir.

Kullanım (src/ai-service klasöründen):
    .venv/Scripts/python -m ingestion.preview
    .venv/Scripts/python -m ingestion.preview --show manuals/x-300-servis-kilavuzu.md
"""
from __future__ import annotations

import argparse
from pathlib import Path

from ingestion.chunker import load_documents

DOCS_ROOT = Path(__file__).resolve().parents[3] / "data" / "docs"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", help="Bu dokümanın tüm parçalarını yazdır (data/docs'a göre yol)")
    args = parser.parse_args()

    docs = load_documents(DOCS_ROOT)
    print(f"{'Doküman':48s} {'Parça':>5s} {'Min':>5s} {'Ort':>5s} {'Maks':>5s}  Roller")
    for d in docs:
        sizes = [c.token_count for c in d.chunks]
        print(f"{d.source_path:48s} {len(sizes):5d} {min(sizes):5d} {sum(sizes)//len(sizes):5d} "
              f"{max(sizes):5d}  {len(d.allowed_roles)}")
    total = sum(len(d.chunks) for d in docs)
    coded = sum(1 for d in docs for c in d.chunks if c.error_code)
    print(f"\nToplam: {len(docs)} doküman, {total} parça, {coded} parça bir hata koduna bağlı.")

    if args.show:
        doc = next(d for d in docs if d.source_path == args.show)
        for c in doc.chunks:
            print("\n" + "=" * 100)
            print(f"[{c.chunk_index}] {c.section_path}  | kod: {c.error_code}  | ~{c.token_count} token")
            print("-" * 100)
            print(c.content[:600] + (" ..." if len(c.content) > 600 else ""))


if __name__ == "__main__":
    main()
