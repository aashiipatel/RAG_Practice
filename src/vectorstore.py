import os
import pickle
import threading
from typing import List, Any, Optional, Dict

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.embeddings import EmbeddingPipeline


class FaissVectorStore:
    """
    FAISS-backed vector store.

    Minimal fix vs. original: wraps IndexFlatL2 in IndexIDMap2 so individual
    vectors can be removed by id (needed for DELETE /documents/{id} and for
    incremental upload without a full rebuild). Metadata is now a dict keyed
    by that same int id, each entry tagged with doc_id so a whole document's
    chunks can be found and removed together.
    """

    def __init__(
        self,
        persist_dir: str = "faiss_store",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        model: Optional[SentenceTransformer] = None,
    ):
        self.persist_dir = persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)

        self.index: Optional[faiss.Index] = None
        self.metadata: Dict[int, Any] = {}
        self._next_id: int = 0
        self._lock = threading.Lock()

        self.embedding_model = embedding_model
        # Reuse a shared model instance if one is passed in (avoids loading
        # the same SentenceTransformer weights twice in memory).
        self.model = model if model is not None else SentenceTransformer(embedding_model)

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _new_ids(self, n: int) -> np.ndarray:
        with self._lock:
            start = self._next_id
            ids = np.arange(start, start + n, dtype=np.int64)
            self._next_id += n
        return ids

    def build_from_documents(self, documents: List[Any], doc_id: Optional[str] = None):
        emb_pipe = EmbeddingPipeline(
            model_name=self.embedding_model,
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            model=self.model,  # reuse the store's already-loaded model
        )
        chunks = emb_pipe.chunk_documents(documents)
        embeddings = emb_pipe.embed_chunks(chunks)

        metadatas = [
            {"text": chunk.page_content, "metadata": chunk.metadata, "doc_id": doc_id}
            for chunk in chunks
        ]
        ids = self.add_embeddings(embeddings.astype(np.float32), metadatas)
        self.save()
        return ids

    def add_embeddings(
        self,
        embeddings: np.ndarray,
        metadatas: Optional[List[Any]] = None,
    ) -> np.ndarray:
        dim = embeddings.shape[1]

        if self.index is None:
            self.index = faiss.IndexIDMap2(faiss.IndexFlatL2(dim))

        ids = self._new_ids(embeddings.shape[0])
        self.index.add_with_ids(embeddings, ids)

        if metadatas:
            for i, meta in zip(ids, metadatas):
                self.metadata[int(i)] = meta

        return ids

    def delete_by_doc_id(self, doc_id: str) -> int:
        """Remove every chunk belonging to doc_id. Returns count removed."""
        if self.index is None:
            return 0
        ids_to_remove = [
            vec_id for vec_id, meta in self.metadata.items()
            if meta.get("doc_id") == doc_id
        ]
        if not ids_to_remove:
            return 0
        id_arr = np.array(ids_to_remove, dtype=np.int64)
        self.index.remove_ids(id_arr)
        for vec_id in ids_to_remove:
            del self.metadata[vec_id]
        self.save()
        return len(ids_to_remove)

    def save(self):
        if self.index is None:
            # Nothing indexed yet (e.g. fresh install, no documents uploaded).
            return
        faiss.write_index(self.index, os.path.join(self.persist_dir, "faiss.index"))
        with open(os.path.join(self.persist_dir, "metadata.pkl"), "wb") as f:
            pickle.dump({"metadata": self.metadata, "next_id": self._next_id}, f)

    def load(self):
        index_path = os.path.join(self.persist_dir, "faiss.index")
        meta_path = os.path.join(self.persist_dir, "metadata.pkl")
        if not (os.path.exists(index_path) and os.path.exists(meta_path)):
            return False
        self.index = faiss.read_index(index_path)
        with open(meta_path, "rb") as f:
            state = pickle.load(f)
        self.metadata = state["metadata"]
        self._next_id = state["next_id"]
        return True

    def search(self, query_embedding: np.ndarray, top_k: int = 5):
        if self.index is None or self.index.ntotal == 0:
            return []
        top_k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, top_k)
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx == -1:
                continue
            results.append({
                "index": int(idx),
                "distance": float(dist),
                "metadata": self.metadata.get(int(idx)),
            })
        return results

    def query(self, query_text: str, top_k: int = 5):
        query_emb = self.model.encode([query_text], convert_to_numpy=True).astype(np.float32)
        return self.search(query_emb, top_k)
