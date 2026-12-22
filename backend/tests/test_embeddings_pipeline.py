from langchain_core.documents import Document

from src.embeddings import EmbeddingPipeline
from backend.tests.conftest import FakeSentenceTransformer


def make_pipeline():
    return EmbeddingPipeline(chunk_size=50, chunk_overlap=10, model=FakeSentenceTransformer())


def test_chunking_splits_long_document():
    pipeline = make_pipeline()
    long_text = "word " * 500
    docs = [Document(page_content=long_text, metadata={"source": "x.txt"})]
    chunks = pipeline.chunk_documents(docs)
    assert len(chunks) > 1
    for c in chunks:
        assert len(c.page_content) <= 50 + 1  # splitter may slightly exceed on word boundaries


def test_chunking_preserves_metadata():
    pipeline = make_pipeline()
    docs = [Document(page_content="short text", metadata={"source": "doc.txt", "page": 1})]
    chunks = pipeline.chunk_documents(docs)
    assert chunks[0].metadata["source"] == "doc.txt"
    assert chunks[0].metadata["page"] == 1


def test_embed_chunks_shape():
    pipeline = make_pipeline()
    docs = [Document(page_content="word " * 100, metadata={"source": "x.txt"})]
    chunks = pipeline.chunk_documents(docs)
    embeddings = pipeline.embed_chunks(chunks)
    assert embeddings.shape[0] == len(chunks)
    assert embeddings.shape[1] == 16  # FakeSentenceTransformer dim
