from datetime import datetime
from fastapi import FastAPI, Query, HTTPException
import chromadb
import config
from indexer import search, upsert_doc, parse_md, ollama_embed
from pathlib import Path

app = FastAPI(title="Obsidian RAG Server")

_client = chromadb.PersistentClient(path=str(config.CHROMA_PATH))
_collection = _client.get_or_create_collection(config.COLLECTION_NAME)
_last_indexed: str = "never"


@app.get("/status")
def status():
    return {
        "total_docs": _collection.count(),
        "last_indexed": _last_indexed,
        "vault_path": str(config.VAULT_PATH),
    }


@app.get("/query")
def query(q: str = Query(..., min_length=1), top_k: int = Query(5, ge=1, le=20)):
    results = search(_collection, q, ollama_embed, top_k=top_k)
    return {"query": q, "results": results}


@app.post("/index")
def index_file(path: str):
    p = Path(path)
    if not p.exists() or p.suffix != ".md":
        raise HTTPException(status_code=400, detail="Invalid .md path")
    global _last_indexed
    doc = parse_md(p)
    upsert_doc(_collection, doc, ollama_embed)
    _last_indexed = datetime.now().isoformat()
    return {"status": "indexed", "path": path}
