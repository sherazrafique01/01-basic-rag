import pytest

from basic_rag.chunking import chunk_text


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
