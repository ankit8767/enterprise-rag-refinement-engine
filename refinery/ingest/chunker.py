"""Split text into chunks that never exceed a fixed size."""

from __future__ import annotations

from refinery.errors import IngestError
from refinery.ingest.models import Chunk, Document

# separators tried from strongest to weakest
BREAKS = ("\n\n", "\n", ". ", " ")


def _check(size: int, overlap: int) -> None:
    # Validate window settings
    if size < 20:
        raise IngestError("chunk size must be at least 20 characters")
    if not 0 <= overlap < size // 2:
        raise IngestError("overlap must be at least 0 and under half the chunk size")


def _cut_point(text: str, start: int, end: int) -> int:
    # Find a natural break point
    floor = start + (end - start) // 2
    for sep in BREAKS:
        at = text.rfind(sep, floor, end)
        if at != -1:
            return at + len(sep)
    return end


def _next_start(text: str, start: int, end: int, overlap: int) -> int:
    # Begin overlap on a word boundary
    if overlap == 0:
        return end
    back = max(end - overlap, start + 1)
    if text[back - 1].isspace():
        return back
    gap = text.find(" ", back, end)
    return end if gap == -1 else gap + 1


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into windows of at most size characters."""
    _check(size, overlap)
    text = text.strip()
    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            end = _cut_point(text, start, end)
        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)
        if end >= len(text):
            break
        start = _next_start(text, start, end, overlap)
    return pieces


def chunk_documents(
    documents: list[Document],
    size: int = 800,
    overlap: int = 100,
) -> list[Chunk]:
    """Chunk every document, numbering chunks per source."""
    chunks: list[Chunk] = []
    for doc in documents:
        for i, piece in enumerate(chunk_text(doc.text, size, overlap)):
            chunks.append(Chunk(source=doc.source, index=i, text=piece))
    return chunks
