import re
from typing import List, Dict, Any, Tuple
from schemas.schemas import Entity, Clause, Recommendation, ClassificationResult


LEGAL_DOC_TYPES = {
    "contract": ["agreement", "contract", "party", "obligation", "term", "clause", "hereby"],
    "legal_notice": ["notice", "hereby", "pursuant", "thereof", "legal", "court"],
    "court_filing": ["petition", "plaintiff", "defendant", "court", "honorable", "jurisdiction"],
    "legal_opinion": ["opinion", "judgment", "held", "ratio", "precedent", "obiter"],
    "affidavit": ["affidavit", "sworn", "deponent", "oath", "declare", "affirm"],
    "power_of_attorney": ["power of attorney", "attorney", "principal", "agent", "authorize"],
    "will_testament": ["will", "testament", "testator", "beneficiary", "bequeath", "inherit"],
    "rental_agreement": ["rent", "lease", "landlord", "tenant", "premises", "rental"],
    "employment": ["employment", "employee", "employer", "salary", "termination", "probation"],
    "nda": ["non-disclosure", "confidential", "proprietary", "nda", "disclosure"],
}

ENTITY_PATTERNS = {
    "PERSON": [
        r"\b(?:Mr\.|Mrs\.|Ms\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b",
        r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",
    ],
    "ORG": [
        r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc\.|Corp\.|LLC|Ltd\.?|Company|Co\.|Pvt\.?|Ltd)\b",
        r"\b(?:Supreme Court|High Court|District Court|Tribunal)\b",
        r"\b(?:Ministry of|Department of|Government of)\s+[A-Z][a-z]+\b",
    ],
    "DATE": [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b",
    ],
    "GPE": [
        r"\b(?:New Delhi|Mumbai|Chennai|Kolkata|Bangalore|Hyderabad|Pune|Ahmedabad)\b",
        r"\b[A-Z][a-z]+,\s*[A-Z][a-z]+\b",
    ],
    "MONEY": [
        r"\bRs\.?\s*\d+(?:,\d{3})*(?:\.\d{2})?\b",
        r"\bINR\s*\d+(?:,\d{3})*(?:\.\d{2})?\b",
        r"\$\d+(?:,\d{3})*(?:\.\d{2})?\b",
    ],
    "LAW": [
        r"\b(?:Section|Sec\.|Article|Clause|Rule)\s*\d+(?:\(\d+\))?(?:\([a-z]\))?\b",
        r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Act,?\s*\d{4}\b",
        r"\bIPC\s*\d+\b",
        r"\bCrPC\s*\d+\b",
    ],
    "COURT": [
        r"\b(?:Supreme Court of [A-Z][a-z]+|High Court of [A-Z][a-z]+)\b",
        r"\b(?:District|Sessions|Family|Consumer)\s+Court\b",
    ],
    "PARTY": [
        r"\b(?:First|Second|Plaintiff|Defendant|Petitioner|Respondent|Appellant)\s+(?:Party)?\b",
    ],
}

CLAUSE_KEYWORDS = {
    "termination": ["termination", "terminate", "end of contract", "expire"],
    "confidentiality": ["confidential", "non-disclosure", "proprietary", "secret"],
    "indemnity": ["indemnify", "indemnification", "hold harmless"],
    "dispute_resolution": ["dispute", "arbitration", "mediation", "jurisdiction"],
    "payment": ["payment", "fee", "compensation", "salary", "consideration"],
    "liability": ["liability", "liable", "responsible", "limitation"],
    "governing_law": ["governing law", "governed by", "laws of", "jurisdiction"],
    "force_majeure": ["force majeure", "act of god", "unforeseeable"],
    "intellectual_property": ["intellectual property", "patent", "copyright", "trademark"],
    "amendment": ["amendment", "modify", "change", "alter"],
}

RECOMMENDATION_TEMPLATES = {
    "contract": [
        {"category": "review", "suggestion": "Ensure all parties are clearly identified with full legal names", "priority": "high"},
        {"category": "review", "suggestion": "Include a clear termination clause with notice period", "priority": "high"},
        {"category": "review", "suggestion": "Add dispute resolution mechanism (arbitration/mediation)", "priority": "medium"},
        {"category": "compliance", "suggestion": "Verify compliance with applicable state/federal laws", "priority": "medium"},
    ],
    "legal_notice": [
        {"category": "format", "suggestion": "Ensure proper legal notice format with reference numbers", "priority": "high"},
        {"category": "content", "suggestion": "Include clear statement of facts and legal basis", "priority": "high"},
        {"category": "timeline", "suggestion": "Specify reasonable response timeline (typically 15-30 days)", "priority": "medium"},
    ],
    "court_filing": [
        {"category": "jurisdiction", "suggestion": "Verify court has proper jurisdiction over the matter", "priority": "high"},
        {"category": "format", "suggestion": "Follow court-specific formatting requirements", "priority": "high"},
        {"category": "documentation", "suggestion": "Attach all relevant supporting documents", "priority": "medium"},
    ],
    "default": [
        {"category": "review", "suggestion": "Have a legal professional review this document", "priority": "high"},
        {"category": "completeness", "suggestion": "Ensure all essential clauses are present", "priority": "medium"},
    ],
}


def classify_fallback(text: str) -> ClassificationResult:
    text_lower = text.lower()
    scores: Dict[str, int] = {}
    
    for doc_type, keywords in LEGAL_DOC_TYPES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[doc_type] = score
    
    if not scores:
        return ClassificationResult(
            doc_type="legal_document",
            confidence=0.5,
            subcategories=["general"]
        )
    
    sorted_types = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    best_type, best_score = sorted_types[0]
    
    total_keywords = sum(len(kw) for kw in LEGAL_DOC_TYPES.values())
    confidence = min(0.95, 0.5 + (best_score / 10))
    
    subcategories = [t for t, s in sorted_types[1:3] if s > 0]
    
    return ClassificationResult(
        doc_type=best_type,
        confidence=confidence,
        subcategories=subcategories if subcategories else None
    )


def extract_entities_fallback(text: str) -> List[Entity]:
    entities = []
    
    for label, patterns in ENTITY_PATTERNS.items():
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                entity = Entity(
                    text=match.group(),
                    label=label,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.75
                )
                if not any(e.start == entity.start and e.label == entity.label for e in entities):
                    entities.append(entity)
    
    entities.sort(key=lambda x: x.start)
    return entities


def extract_clauses_fallback(text: str) -> List[Clause]:
    clauses = []
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        for clause_type, keywords in CLAUSE_KEYWORDS.items():
            if any(kw in sentence_lower for kw in keywords):
                importance = "high" if clause_type in ["termination", "payment", "liability"] else "medium"
                clause = Clause(
                    clause_type=clause_type,
                    text=sentence.strip(),
                    importance=importance,
                    issues=None
                )
                if not any(c.text == clause.text for c in clauses):
                    clauses.append(clause)
                break
    
    return clauses


def generate_recommendations_fallback(doc_type: str, clauses: List[Clause]) -> List[Recommendation]:
    recommendations = []
    
    templates = RECOMMENDATION_TEMPLATES.get(doc_type, RECOMMENDATION_TEMPLATES["default"])
    
    for template in templates[:4]:
        rec = Recommendation(
            category=template["category"],
            suggestion=template["suggestion"],
            priority=template["priority"]
        )
        recommendations.append(rec)
    
    clause_types = [c.clause_type for c in clauses]
    
    if "termination" not in clause_types and doc_type == "contract":
        recommendations.append(Recommendation(
            category="missing",
            suggestion="Add a termination clause specifying conditions and notice period",
            priority="high"
        ))
    
    if "dispute_resolution" not in clause_types:
        recommendations.append(Recommendation(
            category="missing",
            suggestion="Consider adding a dispute resolution clause",
            priority="medium"
        ))
    
    return recommendations


def generate_legal_text_fallback(
    doc_type: str,
    entities: List[Entity],
    clauses: List[Clause],
    original_text: str
) -> str:
    parties = [e.text for e in entities if e.label in ["PERSON", "ORG", "PARTY"]][:5]
    dates = [e.text for e in entities if e.label == "DATE"][:3]
    amounts = [e.text for e in entities if e.label == "MONEY"][:3]
    laws = [e.text for e in entities if e.label == "LAW"][:3]
    
    header = f"LEGAL DOCUMENT - {doc_type.upper().replace('_', ' ')}\n"
    header += "=" * 60 + "\n\n"
    
    content = "PARTIES INVOLVED:\n"
    if parties:
        for i, party in enumerate(parties, 1):
            content += f"  {i}. {party}\n"
    else:
        content += "  [No specific parties identified]\n"
    content += "\n"
    
    if dates:
        content += "RELEVANT DATES:\n"
        for date in dates:
            content += f"  - {date}\n"
        content += "\n"
    
    if amounts:
        content += "FINANCIAL DETAILS:\n"
        for amount in amounts:
            content += f"  - {amount}\n"
        content += "\n"
    
    if laws:
        content += "APPLICABLE LAWS:\n"
        for law in laws:
            content += f"  - {law}\n"
        content += "\n"
    
    content += "KEY CLAUSES IDENTIFIED:\n"
    if clauses:
        for clause in clauses:
            content += f"  [{clause.importance.upper()}] {clause.clause_type.upper()}:\n"
            content += f"    \"{clause.text[:200]}{'...' if len(clause.text) > 200 else ''}\"\n\n"
    else:
        content += "  [No specific clauses identified]\n\n"
    
    content += "SUMMARY:\n"
    content += f"  This document appears to be a {doc_type.replace('_', ' ')}.\n"
    content += f"  Document length: {len(original_text)} characters\n"
    content += f"  Entities found: {len(entities)}\n"
    content += f"  Clauses identified: {len(clauses)}\n"
    
    footer = "\n" + "=" * 60 + "\n"
    footer += "Generated by Lexi Legal AI System (Demo Mode)\n"
    footer += "Note: This is an AI-generated summary. Consult a legal professional.\n"
    
    return header + content + footer
