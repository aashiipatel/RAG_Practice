import os
import shutil
import tempfile
from unittest.mock import MagicMock

import numpy as np
import pytest


class FakeSentenceTransformer:
    """Deterministic, offline stand-in for SentenceTransformer.
    Encodes text to a small fixed-dim vector derived from a hash of the
    text, so identical/similar text yields identical/close vectors without
    downloading real model weights.
    """
    def __init__(self, *args, **kwargs):
        self.dim = 16

    def encode(self, texts, show_progress_bar=False, convert_to_numpy=True):
        vecs = []
        for t in texts:
            rng = np.random.RandomState(abs(hash(t)) % (2**32))
            vecs.append(rng.rand(self.dim).astype(np.float32))
        return np.array(vecs, dtype=np.float32)


class FakeChatGroq:
    def __init__(self, *args, **kwargs):
        pass

    def invoke(self, prompt):
        msg = MagicMock()
        msg.content = "This is a mocked grounded answer based on the retrieved context."
        return msg


@pytest.fixture
def temp_storage_dir():
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def patched_models(monkeypatch):
    """Patch SentenceTransformer and ChatGroq everywhere they're imported."""
    monkeypatch.setattr("src.vectorstore.SentenceTransformer", FakeSentenceTransformer)
    monkeypatch.setattr("src.embeddings.SentenceTransformer", FakeSentenceTransformer)
    monkeypatch.setattr("backend.app.services.rag_service.SentenceTransformer", FakeSentenceTransformer)

    def fake_get_llm(self):
        if self._llm is None:
            self._llm = FakeChatGroq()
        return self._llm

    monkeypatch.setattr(
        "backend.app.services.rag_service.RAGService._get_llm", fake_get_llm
    )
    yield


@pytest.fixture
def test_settings(temp_storage_dir, monkeypatch):
    from backend.app.config import Settings
    return Settings(
        groq_api_key="test-key",
        upload_dir=os.path.join(temp_storage_dir, "uploads"),
        vector_store_dir=os.path.join(temp_storage_dir, "vector_store"),
        registry_path=os.path.join(temp_storage_dir, "documents.json"),
        history_path=os.path.join(temp_storage_dir, "chat_history.json"),
        chunk_size=200,
        chunk_overlap=20,
    )


@pytest.fixture
def rag_service(patched_models, test_settings):
    from backend.app.services.rag_service import RAGService
    return RAGService(test_settings)


@pytest.fixture
def api_client(rag_service):
    from fastapi.testclient import TestClient
    from backend.app import dependencies, main

    # Override by the ORIGINAL function object the routers already bound into
    # their Depends(...) calls at import time - monkeypatching the module
    # attribute afterwards would not affect those already-bound references.
    main.app.dependency_overrides[dependencies.get_rag_service] = lambda: rag_service
    client = TestClient(main.app)
    yield client
    main.app.dependency_overrides.clear()
    dependencies.get_rag_service.cache_clear()
