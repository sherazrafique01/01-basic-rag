"""Ask: retrieve the top chunks, then have Claude answer only from them, with citations.

Run:  uv run python -m basic_rag.ask "How is a late delivery defined?"
"""

import argparse
import os

from anthropic import Anthropic

from basic_rag import config
from basic_rag.search import search

NOT_FOUND = "I don't know based on the indexed documents."

SYSTEM_PROMPT = (
    "You answer questions about the Olist e-commerce dataset and the "
    "contract-first-lakehouse dbt project.\n"
    "Use only the numbered sources below. Cite every claim with its source number in "
    "square brackets, like [1] or [2][3].\n"
    f"If the sources do not contain the answer, reply exactly: {NOT_FOUND}\n"
    "Keep answers to 2-5 sentences."
)


def build_prompt(question: str, hits: list[dict]) -> str:
    """Number each retrieved chunk and label it with its source, then add the question."""
    sources = "\n\n---\n\n".join(
        f"[{i}] (source: {hit['source']}#{hit['chunk']})\n{hit['text']}"
        for i, hit in enumerate(hits, start=1)
    )
    return f"Sources:\n\n{sources}\n\nQuestion: {question}"


def answer(question: str, k: int = config.TOP_K) -> dict:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )

    hits = search(question, k)
    client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    message = client.messages.create(
        model=config.MODEL,
        max_tokens=config.MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_prompt(question, hits)}],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    return {
        "answer": text,
        "hits": hits,
        "input_tokens": message.usage.input_tokens,
        "output_tokens": message.usage.output_tokens,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Answer a question from the indexed documents")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=config.TOP_K)
    args = parser.parse_args()

    result = answer(args.question, args.k)
    print(result["answer"])
    print("\nSources:")
    for i, hit in enumerate(result["hits"], start=1):
        print(f"  [{i}] {hit['source']}#{hit['chunk']}  (distance {hit['distance']:.3f})")
    print(f"\nTokens: {result['input_tokens']} in, {result['output_tokens']} out")


if __name__ == "__main__":
    main()
