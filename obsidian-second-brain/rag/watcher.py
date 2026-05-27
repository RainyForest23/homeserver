import time
import chromadb
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import config
from indexer import parse_md, upsert_doc, ollama_embed

client = chromadb.PersistentClient(path=str(config.CHROMA_PATH))
collection = client.get_or_create_collection(config.COLLECTION_NAME)


class VaultHandler(FileSystemEventHandler):
    def _handle(self, path: str):
        p = Path(path)
        if p.suffix != ".md" or ".obsidian" in str(p):
            return
        try:
            doc = parse_md(p)
            upsert_doc(collection, doc, ollama_embed)
            print(f"Indexed: {p.name}")
        except Exception as e:
            print(f"Error indexing {p}: {e}")

    def on_modified(self, event):
        if not event.is_directory:
            self._handle(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self._handle(event.src_path)


def initial_index():
    vault = config.VAULT_PATH
    md_files = [f for f in vault.rglob("*.md") if ".obsidian" not in str(f)]
    print(f"Initial indexing: {len(md_files)} files")
    for f in md_files:
        try:
            doc = parse_md(f)
            upsert_doc(collection, doc, ollama_embed)
        except Exception as e:
            print(f"Skip {f.name}: {e}")
    print("Initial indexing complete")


if __name__ == "__main__":
    initial_index()
    observer = Observer()
    observer.schedule(VaultHandler(), str(config.VAULT_PATH), recursive=True)
    observer.start()
    print(f"Watching: {config.VAULT_PATH}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
