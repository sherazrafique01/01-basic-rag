"""Fixed-size chunking with overlap: the simplest strategy, kept on purpose for the warm-up."""


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into pieces of `size` characters; each piece repeats the last `overlap`
    characters of the previous one, so a sentence cut at a boundary still appears whole
    in at least one chunk."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")

    text = text.strip()
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks
