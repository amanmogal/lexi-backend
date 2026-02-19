# Development Documentation

## Current Implementation Status

### Backend Architecture (COMPLETE)

The backend follows a clean architecture pattern with clear separation of concerns:

```
main.py → api/routes.py → services/* → utils/* → db/*
```

### API Layer (COMPLETE)

| Component | File | Status | Notes |
|-----------|------|--------|-------|
| Main App | main.py | Done | FastAPI with lifespan events |
| Routes | api/routes.py | Done | 10 endpoints implemented |
| Dependencies | api/deps.py | Done | DB session injection |
| Middleware | api/middleware.py | Done | Logging + Error handling |
| CORS | main.py | Done | All origins allowed for demo |

### Database Layer (COMPLETE)

| Component | File | Status | Notes |
|-----------|------|--------|-------|
| Engine | db/database.py | Done | Async SQLAlchemy |
| Models | db/models.py | Done | 3 tables (documents, ner_requests, classification_requests) |
| CRUD | db/crud.py | Done | Full CRUD operations |
| Supabase | db/database.py | Done | PostgreSQL via asyncpg |

### Services Layer (COMPLETE)

| Service | File | Status | Model | Fallback |
|---------|------|--------|-------|----------|
| Classifier | services/classifier_service.py | Done | BERT | Keyword matching |
| NER | services/ner_service.py | Done | InLegalBERT | Regex patterns |
| Generator | services/generator_service.py | Done | GPT-2 | Templates |
| Recommender | services/recommender_service.py | Done | Sentence-BERT | Rules |
| Pipeline | services/pipeline_service.py | Done | Orchestrator | N/A |
| PDF | services/pdf_service.py | Done | ReportLab | N/A |

### Core Infrastructure (COMPLETE)

| Component | File | Status | Providers |
|-----------|------|--------|-----------|
| Cache | core/cache.py | Done | Redis, Mock |
| Vector DB | core/vector_db.py | Done | Pinecone, ChromaDB, Mock |
| LLM | core/llm.py | Done | OpenAI, LangChain, Mock |

### Schemas (COMPLETE)

| Schema | Purpose |
|--------|---------|
| GenerateRequest | Full pipeline input |
| GenerateResponse | Full pipeline output |
| ClassifyRequest | Classification input |
| ClassificationResult | Classification output |
| NERRequest | NER input |
| NERResult | NER output |
| DocumentResponse | Document data |
| HealthResponse | Health check |

---

## Pending Development

### ML Models (NOT LOADED - NEED TRAINING)

The infrastructure is ready but models need to be trained/fine-tuned:

| Model | Status | Location | Next Steps |
|-------|--------|----------|------------|
| Classifier | Not trained | models/classifier/ | Train BERT on legal docs |
| NER | Not trained | models/ner/ | Fine-tune InLegalBERT |
| Generator | Not trained | models/generator/ | Fine-tune GPT-2/Llama |
| Recommender | Not trained | models/recommender/ | Train sentence encoder |

Current behavior: All services use fallback implementations (keyword matching, regex, templates).

### Database Migrations (NOT IMPLEMENTED)

Currently using SQLAlchemy auto-create. For production:

- Need Alembic migrations
- Migration scripts for schema changes
- Version control for DB schema

### Authentication (NOT IMPLEMENTED)

No auth currently. For production need:

- JWT token authentication
- User management
- Role-based access control
- API key management

### Rate Limiting (NOT IMPLEMENTED)

No rate limiting. For production need:

- Request rate limits
- Per-user quotas
- DDoS protection

### Background Jobs (NOT IMPLEMENTED)

All processing is synchronous. For production need:

- Celery or similar
- Task queue
- Progress tracking
- Retry logic

### Testing (NOT IMPLEMENTED)

No tests currently. Need:

- Unit tests for services
- Integration tests for API
- Model evaluation tests
- Performance benchmarks

---

## Integration Points

### Frontend Connection

Frontend should connect to:

```javascript
const API_BASE = 'http://localhost:8000/api';

// Health check
fetch(`${API_BASE}/health`);

// Generate document
fetch(`${API_BASE}/generate`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'your legal document text...',
    include_pdf: true,
    custom_title: 'Document Analysis'
  })
});

// Get all documents
fetch(`${API_BASE}/documents`);

// Download PDF
window.open(`${API_BASE}/documents/${docId}/pdf`);
```

### Model Loading

Models load lazily on first API call. To preload:

```python
# In model_loader.py, add preload function
async def preload_all_models():
    model_loader.load_classifier()
    model_loader.load_ner()
    model_loader.load_generator()
    model_loader.load_recommender()
```

### Adding New Entity Types

Edit `utils/fallbacks.py`:

```python
ENTITY_PATTERNS = {
    "NEW_ENTITY": [
        r"your_regex_pattern_here",
    ],
    # ... existing patterns
}
```

Update `services/ner_service.py` NER_LABELS dict.

### Adding New Document Types

Edit `utils/fallbacks.py`:

```python
LEGAL_DOC_TYPES = {
    "new_type": ["keyword1", "keyword2", "keyword3"],
    # ... existing types
}

RECOMMENDATION_TEMPLATES = {
    "new_type": [
        {"category": "review", "suggestion": "...", "priority": "high"},
    ],
}
```

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | No | sqlite+aiosqlite:///./legai.db | Local database URL |
| SUPABASE_URL | No | - | Supabase project URL |
| SUPABASE_KEY | No | - | Supabase anon key |
| SUPABASE_DB_URL | No | - | Supabase PostgreSQL URL |
| MODEL_DEVICE | No | cpu | cuda or cpu |
| MODEL_MAX_LENGTH | No | 512 | Max token length |
| CLASSIFIER_MODEL_PATH | No | models/classifier | Path to classifier |
| NER_MODEL_PATH | No | models/ner | Path to NER model |
| GENERATOR_MODEL_PATH | No | models/generator | Path to generator |
| RECOMMENDER_MODEL_PATH | No | models/recommender | Path to recommender |
| OUTPUT_DIR | No | outputs | PDF output directory |
| CACHE_ENABLED | No | true | Enable caching |
| CACHE_TTL_SECONDS | No | 3600 | Cache TTL |
| REDIS_URL | No | - | Redis connection URL |
| VECTOR_DB_TYPE | No | mock | mock/pinecone/chroma |
| VECTOR_DB_URL | No | - | Vector DB connection |
| LLM_PROVIDER | No | mock | mock/openai/langchain |
| LLM_API_KEY | No | - | LLM API key |
| LLM_MODEL | No | gpt-4 | Model name |
| DEBUG | No | true | Debug mode |

---

## Troubleshooting

### Database Connection Issues

```bash
# Check Supabase connection
psql "postgresql://postgres:password@db.project.supabase.co:5432/postgres"

# Check local SQLite
ls -la legai.db
```

### Model Loading Issues

```bash
# Check model files exist
ls -la models/ner/
# Should see: config.json, pytorch_model.bin or model.safetensors

# Test model loading
python -c "from transformers import AutoModel; AutoModel.from_pretrained('models/ner')"
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Use different port
uvicorn main:app --port 8001
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.11+
```
