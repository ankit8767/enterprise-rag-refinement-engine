"""Plain data objects shared by the ingest step."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    """One loaded file."""

    source: str
    text: str


@dataclass(frozen=True)
class Chunk:
    """One slice of a document, small enough to embed."""

    source: str
    index: int
    text: str

    @property
    def id(self) -> str:
        return f"{self.source}#{self.index}"
