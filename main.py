import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pathlib import Path
import time

from api.routes import router as api_router
from api.middleware import LoggingMiddleware, ErrorHandlingMiddleware, logger
from db.database import init_db, check_db_connection
from core.cache import cache_service
from core.vector_db import vector_db_service
from core.llm import llm_service
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info("=" * 60)
    
    logger.info("Initializing database...")
    await init_db()
    db_status = await check_db_connection()
    logger.info(f"Database: {db_status['status']} ({db_status.get('type', 'unknown')})")
    
    logger.info("Initializing vector database...")
    await vector_db_service.initialize()
    vector_status = await vector_db_service.get_status()
    logger.info(f"Vector DB: {vector_status['type']} - {vector_status['status']}")
    
    logger.info("LLM Provider: %s", llm_service.get_model_name())
    logger.info("Cache: %s", "enabled" if settings.CACHE_ENABLED else "disabled")
    
    logger.info("=" * 60)
    logger.info("Server ready! Access API at /docs")
    logger.info("=" * 60)
    
    yield
    
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    description="""
## Lexi Legal AI Backend

A complete AI-powered backend for legal document processing with:

### Features
- Document Classification (BERT-based)
- Named Entity Recognition (InLegalBERT fine-tuned)
- Clause Detection and Analysis
- AI-powered Recommendations
- PDF Generation with ReportLab
- Vector Database Integration (Pinecone/ChromaDB)
- LLM Integration (OpenAI/LangChain)
- Caching Layer (Redis/Memory)

### Tech Stack
- FastAPI + SQLAlchemy (async)
- Pydantic v2 validation
- Supabase PostgreSQL (production) / SQLite (dev)
- Redis caching
- Pinecone/ChromaDB for vector storage
- OpenAI/LangChain for LLM

### Endpoints
- /api/health - System health check
- /api/classify - Document classification
- /api/ner - Named entity extraction
- /api/generate - Full pipeline processing
- /api/documents - Document CRUD operations
- /api/llm/chat - LLM chat interface
- /api/vector/search - Vector similarity search
""",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    debug=settings.DEBUG,
)

app.add_middleware(LoggingMiddleware)
app.add_middleware(ErrorHandlingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8080",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
        "X-Requested-With",
        "X-Request-ID",
    ],
    expose_headers=["X-Process-Time"],
    max_age=600,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "details": errors
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc)
        }
    )


output_dir = Path(settings.OUTPUT_DIR)
output_dir.mkdir(parents=True, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=str(output_dir)), name="outputs")

app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "health": "/api/health",
            "status": "/api/status",
            "classify": "/api/classify",
            "ner": "/api/ner",
            "generate": "/api/generate",
            "documents": "/api/documents",
            "llm_chat": "/api/llm/chat",
            "vector_search": "/api/vector/search"
        }
    }


@app.get("/ping", tags=["Root"])
async def ping():
    return {"pong": int(time.time() * 1000)}
