"""Read text documents from a file or a folder."""

from __future__ import annotations

from pathlib import Path

from refinery.errors import IngestError
from refinery.ingest.models import Document

DEFAULT_EXTENSIONS = (".txt", ".md")
MAX_FILE_BYTES = 2_000_000


def _read_one(path: Path, root: Path) -> Document | None:
    # Read a single text file
    if path.stat().st_size > MAX_FILE_BYTES:
        raise IngestError(f"file is larger than {MAX_FILE_BYTES} bytes: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise IngestError(f"file is not valid utf-8: {path}") from exc
    text = text.strip()
    if not text:
        return None
    source = path.name if path == root else path.relative_to(root).as_posix()
    return Document(source=source, text=text)


def load_path(
    path: str | Path,
    extensions: tuple[str, ...] = DEFAULT_EXTENSIONS,
) -> list[Document]:
    """Load one file, or every matching file under a folder."""
    root = Path(path)
    if not root.exists():
        raise IngestError(f"path does not exist: {root}")

    if root.is_file():
        files = [root]
    else:
        wanted = {ext.lower() for ext in extensions}
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in wanted)

    documents = []
    for file in files:
        doc = _read_one(file, root)
        if doc is not None:
            documents.append(doc)
    return documents
