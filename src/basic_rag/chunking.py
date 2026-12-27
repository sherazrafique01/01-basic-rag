"""Chunking: split a document into sections first (headings, dbt models), then into
fixed-size pieces with overlap inside each section."""

import re

MD_HEADING = re.compile(r"^#{1,6}\s+(.+)$")
YAML_ENTRY = re.compile(r"^(\s*)- name:\s*(\S+)")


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


def split_sections(text: str, suffix: str) -> list[tuple[str, str]]:
    """Split a document into (title, body) sections before size-chunking.

    Markdown (.md): a new section at every heading line.
    dbt YAML (.yml): a new section at every top-level `- name:` entry (one per model,
    seed, snapshot or source); nested `- name:` lines (columns) stay inside their model.
    Anything else: one section with no title.
    """
    lines = text.splitlines()
    if suffix == ".md":
        starts = [
            (i, m.group(1).strip()) for i, line in enumerate(lines) if (m := MD_HEADING.match(line))
        ]
    elif suffix == ".yml":
        entries = [
            (i, len(m.group(1)), m.group(2))
            for i, line in enumerate(lines)
            if (m := YAML_ENTRY.match(line))
        ]
        top = min((indent for _, indent, _ in entries), default=0)
        starts = [(i, name) for i, indent, name in entries if indent == top]
    else:
        starts = []

    if not starts:
        return [("", text)]

    sections: list[tuple[str, str]] = []
    for n, (line_no, title) in enumerate(starts):
        begin = 0 if n == 0 else line_no  # text before the first heading joins the first section
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        sections.append((title, "\n".join(lines[begin:end])))
    return [(title, body) for title, body in sections if body.strip()]
