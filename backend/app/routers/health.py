from fastapi import APIRouter, Depends

from backend.app.dependencies import get_rag_service
from backend.app.schemas.models import HealthResponse
from backend.app.services.rag_service import RAGService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(service: RAGService = Depends(get_rag_service)):
    return service.health()
