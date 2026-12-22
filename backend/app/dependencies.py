from functools import lru_cache

from backend.app.config import get_settings
from backend.app.services.rag_service import RAGService


@lru_cache
def get_rag_service() -> RAGService:
    # lru_cache gives us a process-wide singleton: the embedding model and
    # FAISS index are loaded once, not per-request.
    return RAGService(get_settings())
