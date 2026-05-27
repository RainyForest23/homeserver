import pytest
from pathlib import Path


def test_parse_md_with_frontmatter(tmp_path):
    md = tmp_path / "test.md"
    md.write_text("---\ntags: [test]\n---\n# Hello\nworld content")
    from indexer import parse_md
    doc = parse_md(md)
    assert doc["content"] == "# Hello\nworld content"
    assert doc["tags"] == "['test']"
    assert doc["path"] == str(md)


def test_parse_md_no_frontmatter(tmp_path):
    md = tmp_path / "plain.md"
    md.write_text("# Plain note\nno frontmatter here")
    from indexer import parse_md
    doc = parse_md(md)
    assert "Plain note" in doc["content"]
    assert doc["tags"] == ""


def test_chunk_text():
    from indexer import chunk_text
    text = "a" * 2500
    chunks = chunk_text(text, size=1000)
    assert len(chunks) == 3
    assert len(chunks[0]) == 1000
    assert len(chunks[2]) == 500


def test_chunk_text_short():
    from indexer import chunk_text
    chunks = chunk_text("short text", size=1000)
    assert len(chunks) == 1
    assert chunks[0] == "short text"


def test_upsert_and_search():
    import chromadb
    from indexer import upsert_doc, search

    client = chromadb.Client()
    collection = client.get_or_create_collection("test_vault")

    doc = {
        "path": "/vault/test.md",
        "content": "Obsidian is a powerful note-taking app for building a second brain",
        "tags": "[test]",
        "date": "2026-05-26",
    }
    embed_fn = lambda t: [0.1] * 768

    upsert_doc(collection, doc, embed_fn=embed_fn)
    results = search(collection, "note taking", embed_fn=embed_fn, top_k=1)

    assert len(results) == 1
    assert results[0]["path"] == "/vault/test.md"
    assert results[0]["tags"] == "[test]"


def test_search_empty_collection():
    import chromadb
    from indexer import search

    client = chromadb.Client()
    collection = client.get_or_create_collection("test_empty")
    embed_fn = lambda t: [0.1] * 768

    results = search(collection, "anything", embed_fn=embed_fn, top_k=5)
    assert results == []


def test_upsert_empty_content():
    import chromadb
    from indexer import upsert_doc

    client = chromadb.Client()
    collection = client.get_or_create_collection("test_empty_content")
    doc = {"path": "/vault/empty.md", "content": "", "tags": "", "date": ""}
    embed_fn = lambda t: [0.1] * 768

    upsert_doc(collection, doc, embed_fn=embed_fn)
    assert collection.count() == 0
