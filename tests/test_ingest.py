import pytest

from refinery.errors import IngestError, RefineryError
from refinery.ingest import Chunk, Document, chunk_documents, chunk_text, load_path


def test_load_folder_sorted_and_filtered(tmp_path):
    (tmp_path / "b.md").write_text("second")
    (tmp_path / "a.txt").write_text("first")
    (tmp_path / "skip.pdf").write_text("nope")
    (tmp_path / "empty.txt").write_text("   \n")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.txt").write_text("third")
    docs = load_path(tmp_path)
    assert [d.source for d in docs] == ["a.txt", "b.md", "sub/c.txt"]


def test_load_single_file(tmp_path):
    f = tmp_path / "note.txt"
    f.write_text(" hello ")
    assert load_path(f) == [Document(source="note.txt", text="hello")]


def test_missing_path_and_bad_encoding(tmp_path):
    with pytest.raises(IngestError):
        load_path(tmp_path / "nope")
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"\xff\xfe\x00\xff")
    with pytest.raises(IngestError):
        load_path(bad)


def test_ingest_error_is_a_refinery_error():
    assert issubclass(IngestError, RefineryError)


def test_short_text_is_one_chunk():
    assert chunk_text("short text here, fine.", size=100, overlap=10) == ["short text here, fine."]


def test_chunks_never_exceed_size():
    text = ("word " * 500) + "x" * 300 + (" tail" * 50)
    pieces = chunk_text(text, size=120, overlap=20)
    assert len(pieces) > 5
    assert all(0 < len(p) <= 120 for p in pieces)


def test_no_text_is_lost():
    words = [f"w{i}" for i in range(400)]
    pieces = chunk_text(" ".join(words), size=100, overlap=15)
    seen = set(" ".join(pieces).split())
    assert seen == set(words)


def test_prefers_paragraph_breaks():
    text = ("a" * 60 + "\n\n") + ("b" * 60)
    pieces = chunk_text(text, size=100, overlap=0)
    assert pieces[0] == "a" * 60


@pytest.mark.parametrize("size,overlap", [(10, 0), (100, 60), (100, -1)])
def test_bad_window_settings(size, overlap):
    with pytest.raises(IngestError):
        chunk_text("anything goes here", size=size, overlap=overlap)


def test_chunk_documents_numbers_per_source():
    docs = [Document("a.txt", "x " * 100), Document("b.txt", "y " * 100)]
    chunks = chunk_documents(docs, size=60, overlap=10)
    a = [c for c in chunks if c.source == "a.txt"]
    assert [c.index for c in a] == list(range(len(a)))
    assert isinstance(chunks[0], Chunk)
    assert chunks[0].id == "a.txt#0"
