from basic_rag.ask import NOT_FOUND, SYSTEM_PROMPT, build_prompt

HITS = [
    {"source": "kb/olist_data_dictionary.md", "chunk": 2, "distance": 0.4, "text": "late rule"},
    {"source": "contract-first-lakehouse/README.md", "chunk": 1, "distance": 0.5, "text": "stars"},
]


def test_sources_are_numbered_with_their_labels():
    prompt = build_prompt("How is late defined?", HITS)
    assert "[1] (source: kb/olist_data_dictionary.md#2)" in prompt
    assert "[2] (source: contract-first-lakehouse/README.md#1)" in prompt


def test_question_comes_after_the_sources():
    prompt = build_prompt("How is late defined?", HITS)
    assert prompt.index("Question: How is late defined?") > prompt.index("[2]")


def test_system_prompt_has_the_grounding_rules():
    assert "Use only the numbered sources" in SYSTEM_PROMPT
    assert NOT_FOUND in SYSTEM_PROMPT
