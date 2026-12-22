from fastapi import APIRouter, Depends, HTTPException, UploadFile, File

from backend.app.dependencies import get_rag_service
from backend.app.schemas.models import DocumentListResponse, DocumentOut, DeleteResponse
from backend.app.services.rag_service import RAGService
from backend.app.utils.file_validation import FileValidationError

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    service: RAGService = Depends(get_rag_service),
):
    content = await file.read()
    try:
        entry = service.upload_document(file.filename or "unnamed", content)
    except FileValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to process document: {e}")
    return entry


@router.get("", response_model=DocumentListResponse)
def list_documents(service: RAGService = Depends(get_rag_service)):
    docs = service.list_documents()
    return {"documents": docs, "total": len(docs)}


@router.delete("/{document_id}", response_model=DeleteResponse)
def delete_document(document_id: str, service: RAGService = Depends(get_rag_service)):
    deleted = service.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"doc_id": document_id, "deleted": True}
