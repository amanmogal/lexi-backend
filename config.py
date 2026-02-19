from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
from typing import Optional
import os


class Settings(BaseSettings):
    APP_NAME: str = "Lexi Legal AI Backend"
    APP_VERSION: str = "0.1.0-dev"
    DEBUG: bool = True
    
    DATABASE_URL: str = "sqlite+aiosqlite:///./legai.db"
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    SUPABASE_DB_URL: Optional[str] = None
    
    MODEL_DEVICE: str = "cpu"
    MODEL_MAX_LENGTH: int = 512
    MODEL_BATCH_SIZE: int = 8
    
    CLASSIFIER_MODEL_PATH: str = "models/classifier"
    NER_MODEL_PATH: str = "models/ner"
    GENERATOR_MODEL_PATH: str = "models/generator"
    RECOMMENDER_MODEL_PATH: str = "models/recommender"
    
    OUTPUT_DIR: str = "outputs"
    PDF_FONT_PATH: str = "fonts/NotoSansDevanagari-Regular.ttf"
    
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 3600
    REDIS_URL: Optional[str] = None
    
    VECTOR_DB_TYPE: str = "mock"
    VECTOR_DB_URL: Optional[str] = None
    VECTOR_DB_COLLECTION: str = "legal_documents"
    
    LLM_PROVIDER: str = "mock"
    LLM_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4"
    LLM_EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    @property
    def effective_database_url(self) -> str:
        if self.SUPABASE_DB_URL:
            return self.SUPABASE_DB_URL.replace("postgresql://", "postgresql+asyncpg://")
        return self.DATABASE_URL
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()

Path(settings.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.NER_MODEL_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.CLASSIFIER_MODEL_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.GENERATOR_MODEL_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.RECOMMENDER_MODEL_PATH).mkdir(parents=True, exist_ok=True)
