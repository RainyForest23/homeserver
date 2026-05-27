import os
from pathlib import Path

VAULT_PATH = Path(os.environ.get("VAULT_PATH", Path.home() / "vault" / "RainyForest"))
CHROMA_PATH = Path(os.environ.get("CHROMA_PATH", Path.home() / "second-brain" / "chroma_db"))
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.2"
COLLECTION_NAME = "obsidian_vault"
CHUNK_SIZE = 1000
