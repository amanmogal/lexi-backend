from typing import List
import time

from schemas.schemas import Entity, NERResult
from utils.model_loader import model_loader
from utils.fallbacks import extract_entities_fallback
from config import settings


NER_LABELS = {
    0: "O",
    1: "B-PERSON",
    2: "I-PERSON",
    3: "B-ORG",
    4: "I-ORG",
    5: "B-DATE",
    6: "I-DATE",
    7: "B-GPE",
    8: "I-GPE",
    9: "B-MONEY",
    10: "I-MONEY",
    11: "B-LAW",
    12: "I-LAW",
    13: "B-COURT",
    14: "I-COURT",
    15: "B-PARTY",
    16: "I-PARTY",
}


def extract_with_model(text: str, model, tokenizer) -> List[Entity]:
    import torch
    
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=settings.MODEL_MAX_LENGTH,
        padding=True,
        return_offsets_mapping=True,
    )
    
    offset_mapping = inputs.pop("offset_mapping")[0].tolist()
    inputs = {k: v.to(settings.MODEL_DEVICE) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=-1)[0].tolist()
    
    entities = []
    current_entity = None
    
    for i, (pred, (start, end)) in enumerate(zip(predictions, offset_mapping)):
        if start == end:
            continue
            
        label = NER_LABELS.get(pred, "O")
        
        if label.startswith("B-"):
            if current_entity:
                entities.append(current_entity)
            entity_type = label[2:]
            current_entity = Entity(
                text=text[start:end],
                label=entity_type,
                start=start,
                end=end,
                confidence=0.9
            )
        elif label.startswith("I-") and current_entity:
            entity_type = label[2:]
            if entity_type == current_entity.label:
                current_entity.text += " " + text[start:end]
                current_entity.end = end
        elif label == "O" and current_entity:
            entities.append(current_entity)
            current_entity = None
    
    if current_entity:
        entities.append(current_entity)
    
    return entities


async def extract_entities(text: str, entity_types: List[str] = None) -> NERResult:
    start_time = time.time()
    model_used = "fallback"
    
    model, tokenizer = model_loader.load_ner()
    
    entities: List[Entity] = []
    
    if model is not None and tokenizer is not None:
        try:
            entities = extract_with_model(text, model, tokenizer)
            model_used = "InLegalBERT-fine-tuned"
        except Exception as e:
            print(f"Model NER failed, using fallback: {e}")
            entities = extract_entities_fallback(text)
    else:
        entities = extract_entities_fallback(text)
    
    if entity_types:
        entities = [e for e in entities if e.label in entity_types]
    
    processing_time = int((time.time() - start_time) * 1000)
    
    return NERResult(
        entities=entities,
        model_used=model_used,
        processing_time_ms=processing_time
    )
