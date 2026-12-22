from typing import List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    llm_configured: bool
    vector_store_ready: bool
    indexed_vectors: int


class DocumentOut(BaseModel):
    doc_id: str
    filename: str
    file_type: str
    size_bytes: int
    upload_date: str
    status: str
    chunk_count: int
    error: Optional[str] = None


class DocumentListResponse(BaseModel):
    documents: List[DocumentOut]
    total: int


class DeleteResponse(BaseModel):
    doc_id: str
    deleted: bool


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)
    top_k: Optional[int] = Field(default=None, ge=1, le=20)


class SourceOut(BaseModel):
    document: str
    page: Optional[int] = None
    excerpt: str
    distance: float


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceOut]
    turn_id: str


class HistoryTurn(BaseModel):
    id: str
    question: str
    answer: str
    sources: List[SourceOut]
    timestamp: str


class HistoryResponse(BaseModel):
    turns: List[HistoryTurn]


class StatsResponse(BaseModel):
    document_count: int
    total_chunks: int
    vector_store_status: str
    embedding_model: str
    llm_model: str
    llm_configured: bool
