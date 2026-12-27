import pytest

from basic_rag.chunking import chunk_text, split_sections


def test_short_text_is_one_chunk():
    assert chunk_text("hello world", size=800, overlap=100) == ["hello world"]


def test_empty_text_gives_no_chunks():
    assert chunk_text("   ", size=800, overlap=100) == []


def test_chunks_respect_size_and_overlap():
    text = "abcdefghij" * 25  # 250 characters
    chunks = chunk_text(text, size=100, overlap=20)
    assert [len(c) for c in chunks] == [100, 100, 90]
    assert chunks[0][-20:] == chunks[1][:20]  # the overlap is repeated


def test_last_chunk_reaches_the_end_without_a_duplicate_tail():
    text = "x" * 100
    assert chunk_text(text, size=100, overlap=20) == [text]


@pytest.mark.parametrize("size, overlap", [(0, 0), (100, 100), (100, -1)])
def test_invalid_settings_raise(size, overlap):
    with pytest.raises(ValueError):
        chunk_text("text", size=size, overlap=overlap)


def test_markdown_splits_at_headings_and_keeps_the_heading_with_its_table():
    text = "# Dictionary\nIntro.\n\n## order_payments\n| payment_type | boleto, voucher |\n"
    sections = split_sections(text, ".md")
    assert [title for title, _ in sections] == ["Dictionary", "order_payments"]
    assert "boleto" in sections[1][1] and "## order_payments" in sections[1][1]


def test_yaml_splits_per_model_not_per_column():
    text = (
        "version: 2\nmodels:\n"
        "  - name: fct_order_items\n    columns:\n      - name: order_id\n"
        "  - name: fct_orders\n    columns:\n      - name: review_score\n"
    )
    sections = split_sections(text, ".yml")
    assert [title for title, _ in sections] == ["fct_order_items", "fct_orders"]
    assert "review_score" in sections[1][1]
    assert sections[0][1].startswith("version: 2")  # preamble joins the first section


def test_other_files_are_one_untitled_section():
    assert split_sections("select 1", ".sql") == [("", "select 1")]
