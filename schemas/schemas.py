from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int
    confidence: Optional[float] = None


class Clause(BaseModel):
    clause_type: str
    text: str
    importance: str = "medium"
    issues: Optional[List[str]] = None


class Recommendation(BaseModel):
    category: str
    suggestion: str
    priority: str = "medium"


class ClassificationResult(BaseModel):
    doc_type: str
    confidence: float
    subcategories: Optional[List[str]] = None


class NERResult(BaseModel):
    entities: List[Entity]
    model_used: str
    processing_time_ms: int


class GenerateRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Input text to process")
    include_pdf: bool = True
    custom_title: Optional[str] = None


class ClassifyRequest(BaseModel):
    text: str = Field(..., min_length=10)


class NERRequest(BaseModel):
    text: str = Field(..., min_length=10)
    entity_types: Optional[List[str]] = None


class DocumentCreate(BaseModel):
    original_text: str
    doc_type: Optional[str] = None
    classification_confidence: Optional[int] = None
    entities: Optional[List[Dict[str, Any]]] = None
    clauses: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    generated_text: Optional[str] = None
    pdf_path: Optional[str] = None
    status: str = "pending"


class DocumentUpdate(BaseModel):
    doc_type: Optional[str] = None
    classification_confidence: Optional[int] = None
    entities: Optional[List[Dict[str, Any]]] = None
    clauses: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    generated_text: Optional[str] = None
    pdf_path: Optional[str] = None
    status: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    original_text: str
    doc_type: Optional[str] = None
    classification_confidence: Optional[int] = None
    entities: Optional[List[Dict[str, Any]]] = None
    clauses: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    generated_text: Optional[str] = None
    pdf_path: Optional[str] = None
    pdf_url: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class GenerateResponse(BaseModel):
    document_id: int
    doc_type: str
    classification_confidence: int
    entities: List[Entity]
    clauses: List[Clause]
    recommendations: List[Recommendation]
    generated_text: str
    pdf_url: Optional[str] = None
    status: str


class HealthResponse(BaseModel):
    status: str
    database: str
    models: Dict[str, str]
    version: str = "0.1.0-dev"


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
