"""
Persistent registry of uploaded documents.

This is new, additive bookkeeping that the original project never had -
required for /documents, /documents/{id}, upload dedup, and safe deletion.
It does not replace any existing RAG logic; it just tracks which chunks in
the FAISS store belong to which uploaded file.
"""
import json
import os
import threading
from datetime import datetime, timezone
from typing import Dict, List, Optional


class DocumentRegistry:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._lock = threading.Lock()
        self._docs: Dict[str, dict] = {}
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path, "r") as f:
                self._docs = json.load(f)

    def _save(self):
        tmp_path = self.path + ".tmp"
        with open(tmp_path, "w") as f:
            json.dump(self._docs, f, indent=2)
        os.replace(tmp_path, self.path)

    def find_by_hash(self, file_hash: str) -> Optional[dict]:
        with self._lock:
            for doc in self._docs.values():
                if doc.get("file_hash") == file_hash and doc.get("status") != "deleted":
                    return doc
        return None

    def create(
        self,
        doc_id: str,
        filename: str,
        file_type: str,
        file_hash: str,
        size_bytes: int,
    ) -> dict:
        with self._lock:
            entry = {
                "doc_id": doc_id,
                "filename": filename,
                "file_type": file_type,
                "file_hash": file_hash,
                "size_bytes": size_bytes,
                "upload_date": datetime.now(timezone.utc).isoformat(),
                "status": "processing",
                "chunk_count": 0,
                "error": None,
            }
            self._docs[doc_id] = entry
            self._save()
            return entry

    def mark_indexed(self, doc_id: str, chunk_count: int):
        with self._lock:
            if doc_id in self._docs:
                self._docs[doc_id]["status"] = "indexed"
                self._docs[doc_id]["chunk_count"] = chunk_count
                self._save()

    def mark_failed(self, doc_id: str, error: str):
        with self._lock:
            if doc_id in self._docs:
                self._docs[doc_id]["status"] = "failed"
                self._docs[doc_id]["error"] = error
                self._save()

    def delete(self, doc_id: str) -> bool:
        with self._lock:
            if doc_id in self._docs:
                del self._docs[doc_id]
                self._save()
                return True
            return False

    def get(self, doc_id: str) -> Optional[dict]:
        return self._docs.get(doc_id)

    def list_all(self) -> List[dict]:
        return list(self._docs.values())

    def count(self) -> int:
        return len(self._docs)

    def total_chunks(self) -> int:
        return sum(d.get("chunk_count", 0) for d in self._docs.values())
