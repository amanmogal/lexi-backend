from typing import Optional
from datetime import datetime

from schemas.schemas import (
    GenerateRequest,
    GenerateResponse,
    ClassificationResult,
    NERResult,
    Entity,
    Clause,
    Recommendation,
)
from services.classifier_service import classify_document
from services.ner_service import extract_entities
from services.recommender_service import generate_recommendations
from services.generator_service import generate_legal_text
from services.pdf_service import generate_pdf_document
from utils.fallbacks import extract_clauses_fallback


class PipelineResult:
    def __init__(self):
        self.doc_type: str = ""
        self.classification_confidence: int = 0
        self.entities: list = []
        self.clauses: list = []
        self.recommendations: list = []
        self.generated_text: str = ""
        self.pdf_path: Optional[str] = None
        self.status: str = "pending"


async def run_full_pipeline(request: GenerateRequest) -> PipelineResult:
    result = PipelineResult()
    
    try:
        classification: ClassificationResult = await classify_document(request.text)
        result.doc_type = classification.doc_type
        result.classification_confidence = int(classification.confidence * 100)
        
        ner_result: NERResult = await extract_entities(request.text)
        result.entities = ner_result.entities
        
        result.clauses = extract_clauses_fallback(request.text)
        
        result.recommendations = await generate_recommendations(
            result.doc_type,
            request.text,
            result.entities,
            result.clauses
        )
        
        result.generated_text = await generate_legal_text(
            result.doc_type,
            request.text,
            result.entities,
            result.clauses,
            request.custom_title
        )
        
        if request.include_pdf:
            result.pdf_path = await generate_pdf_document(
                doc_type=result.doc_type,
                generated_text=result.generated_text,
                entities=result.entities,
                clauses=result.clauses,
                recommendations=result.recommendations,
                original_text=request.text,
                custom_title=request.custom_title
            )
        
        result.status = "completed"
        
    except Exception as e:
        result.status = f"error: {str(e)}"
        raise
    
    return result


def pipeline_result_to_response(result: PipelineResult, document_id: int, base_url: str = "") -> GenerateResponse:
    pdf_url = None
    if result.pdf_path:
        filename = result.pdf_path.split("/")[-1].split("\\")[-1]
        pdf_url = f"{base_url}/outputs/{filename}"
    
    return GenerateResponse(
        document_id=document_id,
        doc_type=result.doc_type,
        classification_confidence=result.classification_confidence,
        entities=result.entities,
        clauses=result.clauses,
        recommendations=result.recommendations,
        generated_text=result.generated_text,
        pdf_url=pdf_url,
        status=result.status
    )
