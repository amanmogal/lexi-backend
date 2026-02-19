from typing import List

from schemas.schemas import Entity, Clause, Recommendation
from utils.model_loader import model_loader
from utils.fallbacks import generate_recommendations_fallback
from config import settings


async def generate_recommendations(
    doc_type: str,
    text: str,
    entities: List[Entity],
    clauses: List[Clause]
) -> List[Recommendation]:
    model, tokenizer = model_loader.load_recommender()
    
    if model is not None and tokenizer is not None:
        try:
            return await _generate_with_model(model, tokenizer, doc_type, text, entities, clauses)
        except Exception as e:
            print(f"Model recommendation failed, using fallback: {e}")
    
    return generate_recommendations_fallback(doc_type, clauses)


async def _generate_with_model(
    model,
    tokenizer,
    doc_type: str,
    text: str,
    entities: List[Entity],
    clauses: List[Clause]
) -> List[Recommendation]:
    import torch
    
    entity_summary = ", ".join([f"{e.text}({e.label})" for e in entities[:5]])
    clause_types = [c.clause_type for c in clauses]
    
    prompt = f"""Document Type: {doc_type}
Entities: {entity_summary}
Clauses: {', '.join(clause_types)}

Generate legal recommendations for this document:"""
    
    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=settings.MODEL_MAX_LENGTH,
        padding=True,
    )
    inputs = {k: v.to(settings.MODEL_DEVICE) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model(**inputs)
    
    recommendations = generate_recommendations_fallback(doc_type, clauses)
    
    return recommendations
