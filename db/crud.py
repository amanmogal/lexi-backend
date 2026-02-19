from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import select, func as sql_func
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import Document, NERRequest, ClassificationRequest
from schemas.schemas import DocumentCreate, DocumentUpdate


async def create_document(db: AsyncSession, doc_data: DocumentCreate) -> Document:
    doc = Document(
        original_text=doc_data.original_text,
        original_filename=getattr(doc_data, 'original_filename', None),
        doc_type=doc_data.doc_type,
        classification_confidence=doc_data.classification_confidence,
        entities=doc_data.entities or [],
        entity_count=len(doc_data.entities) if doc_data.entities else 0,
        clauses=doc_data.clauses or [],
        clause_count=len(doc_data.clauses) if doc_data.clauses else 0,
        recommendations=doc_data.recommendations or [],
        recommendation_count=len(doc_data.recommendations) if doc_data.recommendations else 0,
        generated_text=doc_data.generated_text,
        pdf_path=doc_data.pdf_path,
        pdf_generated=bool(doc_data.pdf_path),
        status=doc_data.status,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc


async def get_document(db: AsyncSession, doc_id: int) -> Optional[Document]:
    result = await db.execute(select(Document).where(Document.id == doc_id))
    return result.scalar_one_or_none()


async def get_documents(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100,
    status_filter: str = None,
    doc_type_filter: str = None
) -> List[Document]:
    query = select(Document)
    
    if status_filter:
        query = query.where(Document.status == status_filter)
    if doc_type_filter:
        query = query.where(Document.doc_type == doc_type_filter)
    
    query = query.offset(skip).limit(limit).order_by(Document.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


async def count_documents(db: AsyncSession) -> int:
    result = await db.execute(select(sql_func.count(Document.id)))
    return result.scalar_one()


async def update_document(db: AsyncSession, doc_id: int, update_data: Dict[str, Any]) -> Optional[Document]:
    doc = await get_document(db, doc_id)
    if doc:
        for key, value in update_data.items():
            if hasattr(doc, key) and value is not None:
                setattr(doc, key, value)
        
        if 'entities' in update_data and update_data['entities']:
            doc.entity_count = len(update_data['entities'])
        if 'clauses' in update_data and update_data['clauses']:
            doc.clause_count = len(update_data['clauses'])
        if 'recommendations' in update_data and update_data['recommendations']:
            doc.recommendation_count = len(update_data['recommendations'])
        if 'pdf_path' in update_data and update_data['pdf_path']:
            doc.pdf_generated = True
        
        await db.commit()
        await db.refresh(doc)
    return doc


async def delete_document(db: AsyncSession, doc_id: int) -> bool:
    doc = await get_document(db, doc_id)
    if doc:
        await db.delete(doc)
        await db.commit()
        return True
    return False


async def create_ner_request(
    db: AsyncSession,
    input_text: str,
    entities: List[Dict],
    model_used: str,
    processing_time_ms: int,
    requested_types: List[str] = None
) -> NERRequest:
    req = NERRequest(
        input_text=input_text[:2000],
        input_length=len(input_text),
        entities=entities,
        entity_count=len(entities),
        requested_types=requested_types,
        model_used=model_used,
        model_loaded="fallback" not in model_used.lower(),
        processing_time_ms=processing_time_ms,
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)
    return req


async def get_ner_requests(db: AsyncSession, skip: int = 0, limit: int = 50) -> List[NERRequest]:
    result = await db.execute(
        select(NERRequest)
        .offset(skip)
        .limit(limit)
        .order_by(NERRequest.created_at.desc())
    )
    return result.scalars().all()


async def create_classification_request(
    db: AsyncSession,
    input_text: str,
    predicted_type: str,
    confidence: float,
    subcategories: List[str],
    model_used: str,
    processing_time_ms: int
) -> ClassificationRequest:
    req = ClassificationRequest(
        input_text=input_text[:2000],
        input_length=len(input_text),
        predicted_type=predicted_type,
        confidence=confidence,
        subcategories=subcategories,
        model_used=model_used,
        processing_time_ms=processing_time_ms,
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)
    return req
