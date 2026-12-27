from basic_rag.ask import NOT_FOUND
from basic_rag.evaluate import answer_passes, first_relevant_rank, has_fact, load_questions

HITS = [{"source": "contract-first-lakehouse/README.md"}, {"source": "kb/olist_data_dictionary.md"}]
ANSWERABLE = {"answerable": True, "must_include": ["boleto"]}
OUT_OF_SCOPE = {"answerable": False, "must_include": []}


def test_first_relevant_rank_finds_the_first_match():
    assert first_relevant_rank(HITS, ["olist_data_dictionary.md"]) == 2


def test_first_relevant_rank_is_none_when_missing():
    assert first_relevant_rank(HITS, ["_facts.yml"]) is None


def test_answer_needs_the_fact_and_a_citation():
    assert answer_passes(ANSWERABLE, "Types include boleto and credit_card [1].")
    assert not answer_passes(ANSWERABLE, "Types include boleto and credit_card.")  # no citation
    assert not answer_passes(ANSWERABLE, "Types include credit_card [1].")  # fact missing


def test_a_list_of_alternatives_needs_only_one():
    assert has_fact(["repeat", "same person"], "it links the same person across orders")
    assert not has_fact(["repeat", "same person"], "it is a key")


def test_out_of_scope_must_refuse_exactly():
    assert answer_passes(OUT_OF_SCOPE, NOT_FOUND)
    assert not answer_passes(OUT_OF_SCOPE, "Paris [1].")


def test_eval_file_is_well_formed():
    questions = load_questions()
    assert len(questions) == 10
    for q in questions:
        assert {"id", "question", "answerable", "expected_sources", "must_include"} <= q.keys()
        if q["answerable"]:
            assert q["expected_sources"] and q["must_include"]
