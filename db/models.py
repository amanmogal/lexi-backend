from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, Boolean
from sqlalchemy.sql import func
from db.database import Base


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    original_text = Column(Text, nullable=False)
    original_filename = Column(String(255), nullable=True)
    
    doc_type = Column(String(100), nullable=True)
    classification_confidence = Column(Float, nullable=True)
    classification_details = Column(JSON, nullable=True)
    
    entities = Column(JSON, nullable=True, default=list)
    entity_count = Column(Integer, default=0)
    
    clauses = Column(JSON, nullable=True, default=list)
    clause_count = Column(Integer, default=0)
    
    recommendations = Column(JSON, nullable=True, default=list)
    recommendation_count = Column(Integer, default=0)
    
    generated_text = Column(Text, nullable=True)
    
    pdf_path = Column(String(500), nullable=True)
    pdf_url = Column(String(500), nullable=True)
    pdf_generated = Column(Boolean, default=False)
    
    status = Column(String(50), default="pending")
    error_message = Column(Text, nullable=True)
    
    processing_time_ms = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Document(id={self.id}, type={self.doc_type}, status={self.status})>"


class NERRequest(Base):
    __tablename__ = "ner_requests"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    input_text = Column(Text, nullable=False)
    input_length = Column(Integer, nullable=True)
    
    entities = Column(JSON, nullable=True, default=list)
    entity_count = Column(Integer, default=0)
    
    requested_types = Column(JSON, nullable=True)
    
    model_used = Column(String(100), nullable=True)
    model_loaded = Column(Boolean, default=False)
    
    processing_time_ms = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<NERRequest(id={self.id}, model={self.model_used})>"


class ClassificationRequest(Base):
    __tablename__ = "classification_requests"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    input_text = Column(Text, nullable=False)
    input_length = Column(Integer, nullable=True)
    
    predicted_type = Column(String(100), nullable=True)
    confidence = Column(Float, nullable=True)
    subcategories = Column(JSON, nullable=True)
    
    model_used = Column(String(100), nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<ClassificationRequest(id={self.id}, type={self.predicted_type})>"
