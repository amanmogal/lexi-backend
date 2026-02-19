from typing import List
import time

from schemas.schemas import ClassificationResult
from utils.model_loader import model_loader
from utils.fallbacks import classify_fallback
from config import settings


CLASSIFIER_LABELS = [
    "contract",
    "legal_notice",
    "court_filing",
    "legal_opinion",
    "affidavit",
    "power_of_attorney",
    "will_testament",
    "rental_agreement",
    "employment",
    "nda",
]


def classify_with_model(text: str, model, tokenizer) -> ClassificationResult:
    import torch
    
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=settings.MODEL_MAX_LENGTH,
        padding=True,
    )
    inputs = {k: v.to(settings.MODEL_DEVICE) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probs = torch.softmax(logits, dim=-1)
        predicted_class = torch.argmax(probs, dim=-1).item()
        confidence = probs[0][predicted_class].item()
    
    doc_type = CLASSIFIER_LABELS[predicted_class] if predicted_class < len(CLASSIFIER_LABELS) else "unknown"
    
    top_k = min(3, len(CLASSIFIER_LABELS))
    top_indices = torch.topk(probs[0], top_k).indices.tolist()
    subcategories = [CLASSIFIER_LABELS[i] for i in top_indices if i != predicted_class][:2]
    
    return ClassificationResult(
        doc_type=doc_type,
        confidence=confidence,
        subcategories=subcategories if subcategories else None
    )


async def classify_document(text: str) -> ClassificationResult:
    model, tokenizer = model_loader.load_classifier()
    
    if model is not None and tokenizer is not None:
        try:
            return classify_with_model(text, model, tokenizer)
        except Exception as e:
            print(f"Model classification failed, using fallback: {e}")
    
    return classify_fallback(text)
