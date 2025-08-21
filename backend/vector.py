# backend/vector.py
from pathlib import Path
from typing import List, Tuple

import faiss
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore  # <-- updated import
from langchain.schema import Document

# If you use Ollama embeddings:
from langchain_ollama import OllamaEmbeddings
EMBED = OllamaEmbeddings(model="nomic-embed-text")

INDEX_DIR = Path(__file__).parent / "storage" / "faiss"
# Only ensure the PARENT exists; we'll check the target path before creating
INDEX_DIR.parent.mkdir(parents=True, exist_ok=True)

def _empty_store() -> FAISS:
    """
    Create a FAISS store with a blank index using the correct embedding dimension.
    This lets us initialize/search safely even when there are no docs yet.
    """
    dim = len(EMBED.embed_query("dimension probe"))
    index = faiss.IndexFlatL2(dim)
    return FAISS(
        embedding_function=EMBED,
        index=index,
        docstore=InMemoryDocstore({}),
        index_to_docstore_id={},
    )

def _load_or_create_index() -> FAISS:
    """
    Load an existing index if present.
    If the path exists as a file or is empty, return a safe empty store.
    """
    # If something exists at INDEX_DIR but isn't a directory, don't crash—use an empty store
    if INDEX_DIR.exists() and not INDEX_DIR.is_dir():
        return _empty_store()

    # INDEX_DIR is a directory. If it has saved FAISS files, load; otherwise empty store.
    try:
        if INDEX_DIR.exists() and any(INDEX_DIR.iterdir()):
            return FAISS.load_local(
                str(INDEX_DIR),
                EMBED,
                allow_dangerous_deserialization=True
            )
    except Exception:
        # Corrupted or incomplete index — fall back to empty store
        return _empty_store()

    return _empty_store()

def save_index(store: FAISS) -> None:
    # Ensure the directory exists before saving
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    store.save_local(str(INDEX_DIR))

def add_documents(docs: List[Document]) -> None:
    if not docs:
        return
    store = _load_or_create_index()
    store.add_documents(docs)
    save_index(store)

def search_with_scores(query: str, k: int = 5) -> List[Tuple[Document, float]]:
    store = _load_or_create_index()
    # If the index is empty, FAISS has 0 vectors; return empty list instead of error
    try:
        if getattr(store, "index", None) is not None and store.index.ntotal == 0:
            return []
    except Exception:
        return []
    return store.similarity_search_with_score(query, k=k)
