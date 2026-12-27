"""Ingest: find documents -> chunk -> embed -> store in Chroma.

Run:  uv run python -m basic_rag.ingest
Rebuilds the collection from scratch every time, so a rerun never leaves stale chunks.
"""

from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from basic_rag import config
from basic_rag.chunking import chunk_text


def find_documents(sources: list[Path]) -> list[tuple[str, Path]]:
    """Return (label, path) for every .md/.yml/.sql file under the source folders.
    The label is '<folder name>/<relative path>', used later as the citation."""
    found: list[tuple[str, Path]] = []
    for root in sources:
        if not root.exists():
            print(f"  skipped (not found): {root}")
            continue
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root)
            if any(part in config.SKIP_DIRS for part in rel.parts):
                continue
            if path.is_file() and path.suffix in config.FILE_TYPES:
                found.append((f"{root.name}/{rel.as_posix()}", path))
    return found


def build_index() -> None:
    client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    try:
        client.delete_collection(config.COLLECTION)
    except Exception:
        pass  # first run: nothing to delete

    collection = client.create_collection(
        name=config.COLLECTION,
        embedding_function=DefaultEmbeddingFunction(),  # all-MiniLM-L6-v2, runs locally
        configuration={"hnsw": {"space": "cosine"}},
    )

    ids, documents, metadatas = [], [], []
    docs = find_documents(config.kb_sources())
    for label, path in docs:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for i, chunk in enumerate(chunk_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)):
            ids.append(f"{label}::{i}")
            documents.append(chunk)
            metadatas.append({"source": label, "chunk": i})

    if not documents:
        raise SystemExit("No documents found. Check KB_SOURCES in .env.")

    collection.add(ids=ids, documents=documents, metadatas=metadatas)
    print(f"Indexed {len(docs)} files as {len(documents)} chunks into '{config.COLLECTION}'")


if __name__ == "__main__":
    build_index()
