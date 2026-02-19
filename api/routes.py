import os
import time
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_db
from schemas.schemas import (
    GenerateRequest,
    GenerateResponse,
    ClassifyRequest,
    ClassificationResult,
    NERRequest,
    NERResult,
    DocumentResponse,
    HealthResponse,
)
from services.classifier_service import classify_document
from services.ner_service import extract_entities
from services.pipeline_service import run_full_pipeline, pipeline_result_to_response
from db import crud
from db.database import check_db_connection
from utils.model_loader import model_loader
from core.cache import cache_service, cached
from core.vector_db import vector_db_service
from core.llm import llm_service
from config import settings

router = APIRouter(prefix="/api", tags=["Legal AI API"])


@router.get("/health", response_model=HealthResponse, summary="Check system health")
async def health_check():
    model_status = model_loader.get_status()
    db_status = await check_db_connection()
    cache_status = {"enabled": settings.CACHE_ENABLED, "type": "mock" if not settings.REDIS_URL else "redis"}
    vector_status = await vector_db_service.get_status()
    
    all_healthy = (
        db_status["status"] == "connected"
    )
    
    return HealthResponse(
        status="healthy" if all_healthy else "degraded",
        database=db_status.get("type", "unknown"),
        models=model_status,
        version=settings.APP_VERSION
    )


@router.get("/status", summary="Detailed system status")
async def detailed_status():
    return {
        "app": {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "debug": settings.DEBUG
        },
        "database": await check_db_connection(),
        "cache": {
            "enabled": settings.CACHE_ENABLED,
            "ttl": settings.CACHE_TTL_SECONDS,
            "backend": "redis" if settings.REDIS_URL else "mock"
        },
        "vector_db": await vector_db_service.get_status(),
        "llm": {
            "provider": settings.LLM_PROVIDER,
            "model": llm_service.get_model_name()
        },
        "models": model_loader.get_status()
    }


@router.post(
    "/classify", 
    response_model=ClassificationResult,
    summary="Classify document type"
)
async def classify_text(
    request: ClassifyRequest,
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    
    cache_key = f"classify:{hash(request.text)}"
    cached_result = await cache_service.get(cache_key)
    
    if cached_result:
        return cached_result
    
    result = await classify_document(request.text)
    
    await cache_service.set(cache_key, result.model_dump(), ttl=3600)
    
    processing_time = int((time.time() - start_time) * 1000)
    
    await crud.create_classification_request(
        db=db,
        input_text=request.text,
        predicted_type=result.doc_type,
        confidence=result.confidence,
        subcategories=result.subcategories or [],
        model_used="bert-classifier" if result.confidence > 0.7 else "keyword-fallback",
        processing_time_ms=processing_time
    )
    
    return result


@router.post(
    "/ner", 
    response_model=NERResult,
    summary="Extract named entities"
)
async def extract_entities_endpoint(
    request: NERRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await extract_entities(request.text, request.entity_types)
    
    await crud.create_ner_request(
        db=db,
        input_text=request.text,
        entities=[e.model_dump() for e in result.entities],
        model_used=result.model_used,
        processing_time_ms=result.processing_time_ms,
        requested_types=request.entity_types
    )
    
    return result


@router.post(
    "/generate", 
    response_model=GenerateResponse,
    summary="Full document processing pipeline"
)
async def generate_document(
    request: GenerateRequest,
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    
    try:
        pipeline_result = await run_full_pipeline(request)
        
        doc_create = crud.DocumentCreate(
            original_text=request.text,
            doc_type=pipeline_result.doc_type,
            classification_confidence=pipeline_result.classification_confidence,
            entities=[e.model_dump() for e in pipeline_result.entities],
            clauses=[c.model_dump() for c in pipeline_result.clauses],
            recommendations=[r.model_dump() for r in pipeline_result.recommendations],
            generated_text=pipeline_result.generated_text,
            pdf_path=pipeline_result.pdf_path,
            status=pipeline_result.status,
        )
        
        document = await crud.create_document(db, doc_create)
        
        processing_time = int((time.time() - start_time) * 1000)
        await crud.update_document(db, document.id, {"processing_time_ms": processing_time})
        
        if settings.VECTOR_DB_TYPE != "mock":
            try:
                embedding = await llm_service.embed(request.text[:2000])
                await vector_db_service.insert(
                    id=f"doc_{document.id}",
                    embedding=embedding,
                    metadata={
                        "doc_type": pipeline_result.doc_type,
                        "doc_id": document.id
                    }
                )
            except Exception as e:
                pass
        
        response = pipeline_result_to_response(pipeline_result, document.id)
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline error: {str(e)}"
        )


@router.post("/llm/chat", summary="Chat with LLM about documents")
async def llm_chat(
    messages: List[dict],
    db: AsyncSession = Depends(get_db)
):
    try:
        response = await llm_service.chat(messages)
        return {"response": response, "model": llm_service.get_model_name()}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"LLM error: {str(e)}"
        )


@router.post("/vector/search", summary="Search similar documents")
async def vector_search(
    query: str,
    top_k: int = 5,
    db: AsyncSession = Depends(get_db)
):
    try:
        await vector_db_service.initialize()
        
        query_embedding = await llm_service.embed(query)
        results = await vector_db_service.search(query_embedding, top_k)
        
        return {"query": query, "results": results}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Vector search error: {str(e)}"
        )


@router.get(
    "/documents", 
    response_model=List[DocumentResponse],
    summary="List all documents"
)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: Optional[str] = Query(None),
    doc_type_filter: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    documents = await crud.get_documents(
        db, 
        skip=skip, 
        limit=limit,
        status_filter=status_filter,
        doc_type_filter=doc_type_filter
    )
    
    response = []
    for doc in documents:
        pdf_url = None
        if doc.pdf_path:
            filename = Path(doc.pdf_path).name
            pdf_url = f"/outputs/{filename}"
        
        response.append(DocumentResponse(
            id=doc.id,
            original_text=doc.original_text,
            doc_type=doc.doc_type,
            classification_confidence=int(doc.classification_confidence) if doc.classification_confidence else None,
            entities=doc.entities,
            clauses=doc.clauses,
            recommendations=doc.recommendations,
            generated_text=doc.generated_text,
            pdf_path=doc.pdf_path,
            pdf_url=pdf_url,
            status=doc.status,
            created_at=doc.created_at,
            updated_at=doc.updated_at,
        ))
    
    return response


@router.get("/documents/count", summary="Get document count")
async def get_document_count(db: AsyncSession = Depends(get_db)):
    count = await crud.count_documents(db)
    return {"count": count}


@router.get(
    "/documents/{doc_id}", 
    response_model=DocumentResponse,
    summary="Get document by ID"
)
async def get_document(
    doc_id: int,
    db: AsyncSession = Depends(get_db)
):
    document = await crud.get_document(db, doc_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found"
        )
    
    pdf_url = None
    if document.pdf_path:
        filename = Path(document.pdf_path).name
        pdf_url = f"/outputs/{filename}"
    
    return DocumentResponse(
        id=document.id,
        original_text=document.original_text,
        doc_type=document.doc_type,
        classification_confidence=int(document.classification_confidence) if document.classification_confidence else None,
        entities=document.entities,
        clauses=document.clauses,
        recommendations=document.recommendations,
        generated_text=document.generated_text,
        pdf_path=document.pdf_path,
        pdf_url=pdf_url,
        status=document.status,
        created_at=document.created_at,
        updated_at=document.updated_at,
    )


@router.get("/documents/{doc_id}/pdf", summary="Download document PDF")
async def download_pdf(
    doc_id: int,
    db: AsyncSession = Depends(get_db)
):
    document = await crud.get_document(db, doc_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found"
        )
    
    if not document.pdf_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF not generated for this document"
        )
    
    pdf_path = Path(document.pdf_path)
    if not pdf_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF file not found on disk"
        )
    
    filename = f"legal_document_{doc_id}.pdf"
    
    return FileResponse(
        path=str(pdf_path),
        filename=filename,
        media_type="application/pdf"
    )


@router.delete("/documents/{doc_id}", summary="Delete document")
async def delete_document(
    doc_id: int,
    db: AsyncSession = Depends(get_db)
):
    document = await crud.get_document(db, doc_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found"
        )
    
    if document.pdf_path:
        pdf_path = Path(document.pdf_path)
        if pdf_path.exists():
            try:
                pdf_path.unlink()
            except Exception:
                pass
    
    deleted = await crud.delete_document(db, doc_id)
    
    if deleted:
        return {"message": f"Document {doc_id} deleted successfully", "id": doc_id}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document"
        )
