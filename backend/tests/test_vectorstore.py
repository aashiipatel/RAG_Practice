import os
import numpy as np
from langchain_core.documents import Document

from src.vectorstore import FaissVectorStore
from backend.tests.conftest import FakeSentenceTransformer


def make_store(tmp_path):
    return FaissVectorStore(
        persist_dir=str(tmp_path),
        model=FakeSentenceTransformer(),
        chunk_size=200,
        chunk_overlap=20,
    )


def test_build_and_query(tmp_path):
    store = make_store(tmp_path)
    docs = [Document(page_content="The capital of France is Paris. " * 5, metadata={"source": "geo.txt"})]
    ids = store.build_from_documents(docs, doc_id="doc1")
    assert len(ids) > 0
    results = store.query("What is the capital of France?", top_k=3)
    assert len(results) > 0
    assert results[0]["metadata"]["doc_id"] == "doc1"


def test_persistence_roundtrip(tmp_path):
    store = make_store(tmp_path)
    docs = [Document(page_content="Persistent content for reload test. " * 5, metadata={"source": "p.txt"})]
    store.build_from_documents(docs, doc_id="doc1")
    total_before = store.index.ntotal

    reloaded = make_store(tmp_path)
    loaded = reloaded.load()
    assert loaded is True
    assert reloaded.index.ntotal == total_before
    assert len(reloaded.metadata) == total_before


def test_delete_by_doc_id_removes_only_that_document(tmp_path):
    store = make_store(tmp_path)
    doc_a = [Document(page_content="Alpha document content. " * 5, metadata={"source": "a.txt"})]
    doc_b = [Document(page_content="Beta document content. " * 5, metadata={"source": "b.txt"})]
    store.build_from_documents(doc_a, doc_id="doc_a")
    store.build_from_documents(doc_b, doc_id="doc_b")

    total_before = store.index.ntotal
    removed = store.delete_by_doc_id("doc_a")
    assert removed > 0
    assert store.index.ntotal == total_before - removed
    # No remaining metadata entries should reference doc_a
    assert all(m.get("doc_id") != "doc_a" for m in store.metadata.values())
    assert any(m.get("doc_id") == "doc_b" for m in store.metadata.values())


def test_delete_unknown_doc_id_is_noop(tmp_path):
    store = make_store(tmp_path)
    docs = [Document(page_content="Some content here. " * 5, metadata={"source": "x.txt"})]
    store.build_from_documents(docs, doc_id="doc1")
    removed = store.delete_by_doc_id("does-not-exist")
    assert removed == 0


def test_query_on_empty_store_returns_empty(tmp_path):
    store = make_store(tmp_path)
    assert store.query("anything", top_k=5) == []
