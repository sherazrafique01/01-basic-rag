"""Evaluate retrieval (free) and, optionally, the answers (calls Claude about 10 times).

Run:  uv run python -m basic_rag.evaluate             # retrieval only, no API cost
      uv run python -m basic_rag.evaluate --answers   # retrieval + answer checks
"""

import argparse
import json
import re

from basic_rag import config
from basic_rag.ask import NOT_FOUND, answer
from basic_rag.search import search

QUESTIONS_FILE = config.PROJECT_ROOT / "eval" / "questions.json"
CITATION = re.compile(r"\[\d+\]")


def load_questions() -> list[dict]:
    return json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))


def first_relevant_rank(hits: list[dict], expected_sources: list[str]) -> int | None:
    """Rank (1-based) of the first hit whose source path contains an expected file name."""
    for rank, hit in enumerate(hits, start=1):
        if any(name in hit["source"] for name in expected_sources):
            return rank
    return None


def has_fact(fact: str | list[str], text_lower: str) -> bool:
    """A fact is a string, or a list of alternatives where any one is enough."""
    options = [fact] if isinstance(fact, str) else fact
    return any(option.lower() in text_lower for option in options)


def answer_passes(question: dict, text: str) -> bool:
    """Answerable: no refusal, at least one [n] citation, every must_include fact present.
    Out of scope: exactly the refusal sentence."""
    if not question["answerable"]:
        return text.strip() == NOT_FOUND
    lower = text.lower()
    return (
        NOT_FOUND not in text
        and CITATION.search(text) is not None
        and all(has_fact(fact, lower) for fact in question["must_include"])
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the eval questions")
    parser.add_argument("--answers", action="store_true", help="also ask Claude and check answers")
    args = parser.parse_args()

    questions = load_questions()
    answerable = [q for q in questions if q["answerable"]]
    hits_found, reciprocal_ranks, answers_passed = 0, 0.0, 0
    tokens_in, tokens_out, skipped = 0, 0, 0

    for q in questions:
        passed = None
        if args.answers:
            result = answer(q["question"])
            hits = result["hits"]
            passed = answer_passes(q, result["answer"])
            answers_passed += passed
            tokens_in += result["input_tokens"]
            tokens_out += result["output_tokens"]
            skipped += result["skipped_llm"]
        else:
            hits = search(q["question"])

        rank = first_relevant_rank(hits, q["expected_sources"]) if q["answerable"] else None
        if rank:
            hits_found += 1
            reciprocal_ranks += 1 / rank

        if not q["answerable"]:
            retrieval = "n/a (out of scope)"
        else:
            retrieval = f"hit @ rank {rank}" if rank else "MISS"
        line = f"{q['id']}  top={hits[0]['distance']:.2f}  {retrieval:<20}"
        if passed is not None:
            line += f"  answer {'PASS' if passed else 'FAIL'}"
        print(f"{line}  {q['question']}")
        if passed is False:
            print(f"     answer was: {' '.join(result['answer'].split())[:200]}")

    n = len(answerable)
    mrr = reciprocal_ranks / n
    print(f"\nRetrieval: hit rate @{config.TOP_K} = {hits_found}/{n}, MRR = {mrr:.2f}")
    if args.answers:
        print(f"Answers:   {answers_passed}/{len(questions)} passed")
        print(f"Cost:      {tokens_in} tokens in, {tokens_out} out; Claude skipped {skipped} times")


if __name__ == "__main__":
    main()
