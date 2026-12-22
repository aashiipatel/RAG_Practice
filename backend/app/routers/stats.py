from fastapi import APIRouter, Depends

from backend.app.dependencies import get_rag_service
from backend.app.schemas.models import StatsResponse
from backend.app.services.rag_service import RAGService

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=StatsResponse)
def stats(service: RAGService = Depends(get_rag_service)):
    return service.stats()
