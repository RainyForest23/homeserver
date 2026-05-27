import frontmatter
from pathlib import Path
from typing import Callable
import config


def parse_md(path: Path) -> dict:
    post = frontmatter.load(str(path))
    return {
        "path": str(path),
        "content": post.content,
        "tags": str(post.metadata.get("tags", "")),
        "date": str(post.metadata.get("date", "")),
    }


def chunk_text(text: str, size: int = config.CHUNK_SIZE) -> list[str]:
    return [text[i:i + size] for i in range(0, len(text), size)]


def upsert_doc(collection, doc: dict, embed_fn: Callable) -> None:
    chunks = chunk_text(doc["content"])
    if not chunks:
        return
    for i, chunk in enumerate(chunks):
        chunk_id = f"{doc['path']}::chunk{i}"
        embedding = embed_fn(chunk)
        collection.upsert(
            ids=[chunk_id],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{"path": doc["path"], "tags": doc["tags"], "date": doc["date"]}],
        )


def search(collection, query: str, embed_fn: Callable, top_k: int = 5) -> list[dict]:
    embedding = embed_fn(query)
    n = min(top_k, collection.count())
    if n == 0:
        return []
    results = collection.query(query_embeddings=[embedding], n_results=n)
    return [
        {"path": m["path"], "content": d, "tags": m["tags"]}
        for m, d in zip(results["metadatas"][0], results["documents"][0])
    ]


def ollama_embed(text: str) -> list[float]:
    import ollama
    response = ollama.embeddings(model=config.EMBED_MODEL, prompt=text)
    return response["embedding"]
