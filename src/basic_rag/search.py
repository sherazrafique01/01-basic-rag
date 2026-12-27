"""Retrieve: embed the question and return the closest chunks.

Run:  uv run python -m basic_rag.search "How is a late delivery defined?"
"""

import argparse

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from basic_rag import config


def search(question: str, k: int = config.TOP_K) -> list[dict]:
    client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    collection = client.get_collection(
        config.COLLECTION, embedding_function=DefaultEmbeddingFunction()
    )
    result = collection.query(
        query_texts=[question],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"source": meta["source"], "chunk": meta["chunk"], "distance": dist, "text": doc}
        for doc, meta, dist in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0], strict=True
        )
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Show the chunks closest to a question")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=config.TOP_K)
    args = parser.parse_args()

    for rank, hit in enumerate(search(args.question, args.k), start=1):
        preview = " ".join(hit["text"].split())[:160]
        print(f"{rank}. distance={hit['distance']:.3f}  {hit['source']}#{hit['chunk']}")
        print(f"   {preview}...\n")


if __name__ == "__main__":
    main()
