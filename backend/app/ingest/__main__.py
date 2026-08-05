"""CLI ingest.

Contoh:
    python -m app.ingest --all
    python -m app.ingest --url "https://..." --title "Judul" --category service
    python -m app.ingest --check-retrieval "Apa tugas dan fungsi BBLSDM Medan?"
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest knowledge base BBLSDM")
    parser.add_argument("--all", action="store_true", help="ingest semua sumber di sources.py")
    parser.add_argument("--url", help="ingest satu URL")
    parser.add_argument("--title", help="judul dokumen (untuk --url)")
    parser.add_argument("--category", default="organization", help="kategori metadata")
    parser.add_argument("--check-retrieval", metavar="PERTANYAAN",
                        help="uji retrieval: tampilkan top-k chunk untuk sebuah pertanyaan")
    args = parser.parse_args()

    from app import models as _models  # noqa: F401 — daftarkan seluruh tabel ke metadata
    from app.db import Base, get_engine, get_sessionmaker

    Base.metadata.create_all(get_engine())

    db = get_sessionmaker()()
    try:
        if args.all:
            from app.ingest.pipeline import ingest_all

            result = ingest_all(db)
            print(f"\nSelesai: {result['success']} sumber berhasil.")
            for f in result["failed"]:
                print(f"  GAGAL: {f['url']} -> {f['error']}")
        elif args.url:
            if not args.title:
                parser.error("--url membutuhkan --title")
            from app.ingest.pipeline import ingest_url

            doc = ingest_url(db, url=args.url, title=args.title, category=args.category)
            print(f"OK: {doc.id if doc else 'dilewati'}")
        elif args.check_retrieval:
            from app.rag.retriever import retrieve

            hits = retrieve(db, args.check_retrieval)
            if not hits:
                print("(tidak ada chunk di atas threshold — jalur 'tidak ditemukan')")
            for h in hits:
                print(f"\n--- skor {h.similarity:.3f} | {h.doc_title} ---")
                print(h.content[:300].replace("\n", " "))
        else:
            parser.print_help()
    finally:
        db.close()


if __name__ == "__main__":
    main()
