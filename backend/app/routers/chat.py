from fastapi import APIRouter, Depends, HTTPException

from backend.app.dependencies import get_rag_service
from backend.app.schemas.models import ChatRequest, ChatResponse, HistoryResponse
from backend.app.services.rag_service import RAGService

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, service: RAGService = Depends(get_rag_service)):
    try:
        return service.answer_question(req.question, top_k=req.top_k)
    except RuntimeError as e:
        # e.g. GROQ_API_KEY not configured
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/chat/history", response_model=HistoryResponse)
def get_history(service: RAGService = Depends(get_rag_service)):
    return {"turns": service.get_history()}


@router.delete("/chat/history")
def clear_history(service: RAGService = Depends(get_rag_service)):
    service.clear_history()
    return {"cleared": True}
