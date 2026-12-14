"""Split markdown policy documents into heading-scoped, overlapping word chunks."""

import re

HEADING = re.compile(r"^#{1,6}\s+(.*)$")


def split_sections(markdown: str) -> list[tuple[str, str]]:
    """Group non-empty body text under the nearest markdown heading."""
    sections: list[tuple[str, str]] = []
    heading = "Overview"
    lines: list[str] = []
    for raw_line in markdown.splitlines():
        match = HEADING.match(raw_line.strip())
        if match:
            body = "\n".join(lines).strip()
            if body:
                sections.append((heading, body))
            heading = match.group(1).strip() or "Overview"
            lines = []
        else:
            lines.append(raw_line)
    body = "\n".join(lines).strip()
    if body:
        sections.append((heading, body))
    return sections


def split_words(text: str, max_words: int = 120, overlap: int = 20) -> list[str]:
    """Cut long text into windows that share a few words at the edges."""
    if overlap >= max_words:
        raise ValueError("overlap must be smaller than max_words")
    words = text.split()
    if not words:
        return []
    pieces: list[str] = []
    start = 0
    while start < len(words):
        pieces.append(" ".join(words[start : start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return pieces


def chunk_document(markdown: str, max_words: int = 120) -> list[tuple[str, str]]:
    """Return (section, chunk_text) pairs for every non-empty section."""
    chunks: list[tuple[str, str]] = []
    for section, body in split_sections(markdown):
        for piece in split_words(body, max_words=max_words):
            chunks.append((section, piece))
    return chunks
