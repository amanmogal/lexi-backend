# Development Documentation

## Implementation Status

### Architecture Overview

The backend follows clean architecture with clear separation:

```
Request → Middleware → Routes → Services → Utils/DB → Response
```

---

## Completed Implementation

### API Layer

| Component | File | Description |
|-----------|------|-------------|
| Main Application | `main.py` | FastAPI app with lifespan events |
| API Routes | `api/routes.py` | 12 REST endpoints |
| Dependencies | `api/deps.py` | Database session injection |
| Logging Middleware | `api/middleware.py` | Request/response logging |
| Error Middleware | `api/middleware.py` | Global exception handling |
| CORS Configuration | `main.py` | Cross-origin support |

### Database Layer

| Component | File | Description |
|-----------|------|-------------|
| Async Engine | `db/database.py` | SQLAlchemy async engine |
| ORM Models | `db/models.py` | 3 tables defined |
| CRUD Operations | `db/crud.py` | Full CRUD implementation |
| Supabase Support | `db/database.py` | PostgreSQL via asyncpg |

**Database Tables:**
- `documents` - Main document storage
- `ner_requests` - NER request logging
- `classification_requests` - Classification logging

### Services Layer

| Service | File | Model Support | Fallback |
|---------|------|---------------|----------|
| Classifier | `services/classifier_service.py` | BERT | Keyword matching |
| NER | `services/ner_service.py` | InLegalBERT | Regex patterns |
| Generator | `services/generator_service.py` | GPT-2/Llama | Templates |
| Recommender | `services/recommender_service.py` | Sentence-BERT | Rule engine |
| Pipeline | `services/pipeline_service.py` | Orchestrator | N/A |
| PDF | `services/pdf_service.py` | ReportLab | N/A |

### Core Infrastructure

| Component | File | Providers |
|-----------|------|-----------|
| Caching | `core/cache.py` | Redis, In-memory |
| Vector DB | `core/vector_db.py` | Pinecone, ChromaDB, Mock |
| LLM | `core/llm.py` | OpenAI, LangChain, Mock |

---

## API Endpoints Reference

### Health Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Root info |
| GET | `/ping` | Latency check |
| GET | `/api/health` | Health status |
| GET | `/api/status` | Detailed status |

### Processing Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/classify` | Document classification |
| POST | `/api/ner` | Entity extraction |
| POST | `/api/generate` | Full pipeline |

### Document Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/documents` | List documents |
| GET | `/api/documents/count` | Count documents |
| GET | `/api/documents/{id}` | Get document |
| GET | `/api/documents/{id}/pdf` | Download PDF |
| DELETE | `/api/documents/{id}` | Delete document |

### LLM Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/llm/chat` | Chat with LLM |
| POST | `/api/vector/search` | Vector similarity search |

---

## Configuration Reference

### Required Environment Variables

None - all have defaults for demo mode.

### Optional Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | `true` | Enable debug mode |
| `DATABASE_URL` | SQLite | Database connection |
| `SUPABASE_DB_URL` | - | Supabase PostgreSQL |
| `MODEL_DEVICE` | `cpu` | cuda or cpu |
| `CLASSIFIER_MODEL_PATH` | `models/classifier` | Path to model |
| `NER_MODEL_PATH` | `models/ner` | Path to model |
| `CACHE_ENABLED` | `true` | Enable caching |
| `REDIS_URL` | - | Redis connection |
| `VECTOR_DB_TYPE` | `mock` | Vector DB type |
| `LLM_PROVIDER` | `mock` | LLM provider |
| `LLM_API_KEY` | - | API key for LLM |

---

## Database Configuration

### SQLite (Default)

```bash
DATABASE_URL=sqlite+aiosqlite:///./legai.db
```

No setup required - database created automatically.

### Supabase PostgreSQL

```bash
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJ...
SUPABASE_DB_URL=postgresql://postgres.xxxxx:password@aws-0-region.pooler.supabase.com:6543/postgres
```

Setup steps:
1. Create project at supabase.com
2. Get credentials from Settings > API
3. Get database URL from Settings > Database
4. Add to `.env` file

---

## ML Model Integration

### Model Directory Structure

```
models/
├── classifier/
│   ├── config.json
│   ├── pytorch_model.bin (or model.safetensors)
│   └── tokenizer files...
├── ner/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── tokenizer files...
├── generator/
│   └── ...
└── recommender/
    └── ...
```

### Adding Trained Models

1. Train your model or download pre-trained
2. Save to appropriate directory
3. Update path in `.env` if different
4. Restart server - models load on first API call

### Model Requirements

**Classifier:**
- HuggingFace `AutoModelForSequenceClassification`
- Labels: document types

**NER:**
- HuggingFace `AutoModelForTokenClassification`
- Labels: B-PERSON, I-PERSON, B-ORG, etc.

**Generator:**
- HuggingFace `AutoModelForCausalLM`
- Trained on legal text

**Recommender:**
- HuggingFace `AutoModel` (sentence encoder)

---

## Extending the System

### Adding New Entity Types

Edit `utils/fallbacks.py`:

```python
ENTITY_PATTERNS = {
    "NEW_ENTITY": [
        r"your_regex_pattern",
    ],
}
```

Update `services/ner_service.py`:

```python
NER_LABELS = {
    ...,
    17: "B-NEW_ENTITY",
    18: "I-NEW_ENTITY",
}
```

### Adding New Document Types

Edit `utils/fallbacks.py`:

```python
LEGAL_DOC_TYPES = {
    "new_type": ["keyword1", "keyword2"],
}

RECOMMENDATION_TEMPLATES = {
    "new_type": [
        {"category": "review", "suggestion": "...", "priority": "high"},
    ],
}
```

### Adding New Endpoints

1. Define schema in `schemas/schemas.py`
2. Add route in `api/routes.py`
3. Implement logic in services
4. Update documentation

---

## Pending Development

### High Priority

| Feature | Status | Effort |
|---------|--------|--------|
| NER Model Training | Pending | High |
| Classifier Training | Pending | High |
| Authentication (JWT) | Not Started | Medium |
| Rate Limiting | Not Started | Low |

### Medium Priority

| Feature | Status | Effort |
|---------|--------|--------|
| Alembic Migrations | Not Started | Low |
| Background Jobs | Not Started | Medium |
| WebSocket Support | Not Started | Medium |
| Unit Tests | Not Started | High |

### Low Priority

| Feature | Status | Effort |
|---------|--------|--------|
| Multi-tenant | Not Started | High |
| Audit Logging | Not Started | Medium |
| Analytics | Not Started | Medium |
| A/B Testing | Not Started | High |

---

## Troubleshooting

### Database Connection

```bash
# Test Supabase connection
psql "your-supabase-db-url"

# Check SQLite
ls -la legai.db
```

### Model Loading

```bash
# Verify model files
ls -la models/ner/
# Should contain: config.json, pytorch_model.bin

# Test model loading
python -c "from transformers import AutoModel; AutoModel.from_pretrained('models/ner')"
```

### Port Conflicts

```bash
# Find process on port 8000
netstat -ano | findstr :8000   # Windows
lsof -i :8000                  # macOS/Linux

# Use different port
uvicorn main:app --port 8001
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Verify Python version
python --version  # Should be 3.11+
```

---

## Development Commands

```bash
# Run development server
uvicorn main:app --reload

# Run with specific host/port
uvicorn main:app --host 0.0.0.0 --port 8000

# Run production server
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker

# Format code (if black installed)
black .

# Type check (if mypy installed)
mypy .
```

---

## File Count Summary

| Category | Count | Files |
|----------|-------|-------|
| Main | 2 | main.py, config.py |
| API | 4 | routes.py, deps.py, middleware.py, __init__.py |
| Core | 4 | cache.py, vector_db.py, llm.py, __init__.py |
| Database | 4 | database.py, models.py, crud.py, __init__.py |
| Schemas | 2 | schemas.py, __init__.py |
| Services | 7 | 6 services + __init__.py |
| Utils | 3 | model_loader.py, fallbacks.py, __init__.py |
| Config | 4 | requirements.txt, .env.example, .gitignore |
| Docs | 2 | README.md, DEVELOPMENT.md |
| **Total** | **32** | |

---

## Demo Mode

The system runs in demo mode by default with:

- SQLite database (auto-created)
- In-memory caching
- Mock vector database
- Mock LLM responses
- Fallback implementations for all ML services

This allows full API testing without any external dependencies.

For production, configure:
- Supabase database
- Redis caching
- Pinecone/ChromaDB
- OpenAI API
- Trained ML models
