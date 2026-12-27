# 01-basic-rag

![CI](https://github.com/sherazrafique01/01-basic-rag/actions/workflows/ci.yml/badge.svg)

Ask questions in plain English about the Olist e-commerce data and the [contract-first-lakehouse](https://github.com/sherazrafique01/contract-first-lakehouse) dbt project, and get answers grounded in those documents, with numbered citations. Built from scratch, without a framework, to learn every step of retrieval-augmented generation, and measured with an eval before and after each change.

```text
$ python -m basic_rag.ask "How is a late delivery defined?"
A late delivery is one where the delivered date is after the estimated delivery date.
`is_late_delivery` is true when the delivered date is strictly greater than
`estimated_delivery_date` [4] ... On this basis, 6.8% of delivered orders arrive late [3].

Sources:
  [1] contract-first-lakehouse/transform/models/marts/fct_order_items.sql#1  (distance 0.470)
  ...
```

## How it works

```mermaid
flowchart LR
    subgraph ingest["Ingest (python -m basic_rag.ingest)"]
        A["kb/ data dictionary +<br/>contract-first-lakehouse docs"] --> B["Split by heading<br/>or dbt model"]
        B --> C["800-char chunks +<br/>[file > section] header"]
        C --> D["Embed locally<br/>all-MiniLM-L6-v2"]
        D --> E[("Chroma<br/>cosine")]
    end
    subgraph query["Ask (python -m basic_rag.ask)"]
        Q["Question"] --> F["Embed + top 5"]
        E --> F
        F --> G{"Closest chunk<br/>farther than 0.65?"}
        G -->|yes| H["I don't know<br/>(no LLM call)"]
        G -->|no| I["Claude answers only<br/>from numbered sources"]
        I --> J["Answer + citations"]
    end
```

| Step | File | What happens |
| --- | --- | --- |
| Find documents | `ingest.py` | `.md`, `.yml` and `.sql` files from `kb/` and the dbt repo; generated folders and hidden files skipped |
| Chunk | `chunking.py` | Split markdown by heading and dbt YAML by model, then 800-character pieces with 100 overlap; every chunk starts with `[file > section]` |
| Embed + store | `ingest.py` | Chroma's built-in `all-MiniLM-L6-v2` (384 dimensions, runs on CPU, free); full rebuild each run so no stale chunks |
| Retrieve | `search.py` | Embed the question with the same model, return the 5 nearest chunks by cosine distance |
| Answer | `ask.py` | System prompt: use only the numbered sources, cite every claim, otherwise reply exactly "I don't know based on the indexed documents." Off-topic questions are refused before any API call |
| Evaluate | `evaluate.py` | 10 questions (8 answerable, 2 out of scope): retrieval hit rate and MRR (free), answer checks (about 10 Claude calls) |

## Results

| | Baseline: fixed-size chunks | Heading-aware chunks + context headers |
| --- | --- | --- |
| Files / chunks | 51 / 89 | 50 / 101 |
| Retrieval hit rate @5 | 8/8 | 8/8 |
| MRR | 0.90 | 0.78* |
| **Answers passed** | **8/10** | **9/10** |
| Claude calls skipped | 0 | 1 |

\* README sections now outrank the files listed as expected sources, even where the README is a valid source: file-level retrieval metrics and answer quality are not the same thing.

**What fixed q07 ("Which payment types…?"):** fixed-size chunking had split the `order_payments` heading from the table row listing `credit_card, boleto, voucher`. Splitting by heading keeps the whole 493-character section in one chunk, which now ranks first (distance 0.46 → 0.35).

**Known limitation, q04 ("What columns does fct_orders contain?"):** the answer is spread over three YAML chunks of `data_type:` lines that don't resemble a plain-English question. Raising k from 5 to 10 doubled input tokens (about 1.5k → 3.1k) and still missed them, so k stays at 5. The fix is parent-document retrieval (match a small chunk, send the whole section), planned for the next RAG project.

## Design decisions

- **No framework.** Chunking, retrieval, prompting and evaluation are about 300 lines of plain Python, so every step is visible and testable.
- **Eval before improvements.** Every change was measured against the same 10 questions; a scorer false negative was fixed in the eval, never by loosening a real failure.
- **Two refusal layers.** A distance threshold rejects off-topic questions for free; the grounding prompt handles on-topic questions the documents can't answer (for example, revenue for a year the data doesn't cover).
- **Local embeddings, small LLM.** Embedding costs nothing; each answer is about 1.5k input tokens on a Haiku-class model.
- **Secrets stay out of git.** The key lives in a git-ignored `.env`; a pre-commit hook blocks any file containing an Anthropic key.
- **Pinned around a broken release.** `tokenizers` 1.0 removed a method Chroma calls, so `pyproject.toml` caps it below 1.0 with a comment explaining when to remove the cap.

## Run it

1. Clone this repo and [contract-first-lakehouse](https://github.com/sherazrafique01/contract-first-lakehouse) side by side.
2. `uv sync`
3. Copy `.env.example` to `.env` and set `ANTHROPIC_API_KEY`.
4. `uv run python -m basic_rag.ingest` (the first run downloads the embedding model, about 80 MB, once).
5. `uv run python -m basic_rag.ask "Your question"`
6. `uv run python -m basic_rag.evaluate` (free) or `uv run python -m basic_rag.evaluate --answers`.
7. `uv run pytest` runs the 20 tests (no API key needed).

## Repository layout

```
kb/                     Olist data dictionary (markdown)
eval/questions.json     10 eval questions with expected sources and facts
src/basic_rag/
  config.py             settings from .env with defaults
  chunking.py           section splitting + fixed-size chunks with overlap
  ingest.py             find, chunk, add headers, embed, store in Chroma
  search.py             top-k retrieval
  ask.py                grounded prompt, Claude call, distance shortcut
  evaluate.py           hit rate, MRR, answer checks, token cost
tests/                  20 unit tests (no API, no model download)
.github/workflows/      CI: lint, format check, tests
```

## Next steps

- Parent-document retrieval for list questions (fixes q04).
- Hybrid search (keywords + embeddings) for exact names and codes.
- LLM-as-judge scoring, and several runs per question, because answer wording varies between runs.

## Data

Questions are answered from a data dictionary written for the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and from the documentation and code of [contract-first-lakehouse](https://github.com/sherazrafique01/contract-first-lakehouse). No Olist data is stored in this repo.