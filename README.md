# Lexi Legal AI Backend

A complete AI-powered backend for legal document analysis and generation. Built with FastAPI, designed for seamless integration with machine learning models for document classification, NER, clause detection, and legal text generation.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Database Setup](#database-setup)
- [ML Model Integration](#ml-model-integration)
- [LLM Integration](#llm-integration)
- [Vector Database](#vector-database)
- [Caching](#caching)
- [Development Status](#development-status)
- [Future Roadmap](#future-roadmap)

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React/Vue)                      │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Routes     │  │  Middleware  │  │   Services   │          │
│  │  (API Layer) │  │  (CORS/Log)  │  │ (Processing) │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Database   │  │   Cache      │  │  Vector DB   │
│  (Supabase)  │  │  (Redis)     │  │ (Pinecone)   │
└──────────────┘  └──────────────┘  └──────────────┘
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ ML Models    │  │ LLM Service  │  │ File Storage │
│ (Transformers│  │  (OpenAI)    │  │   (Local/S3) │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Features

### Core Features (Implemented)

| Feature | Status | Description |
|---------|--------|-------------|
| Document Classification | Done | BERT-based document type prediction |
| Named Entity Recognition | Done | InLegalBERT fine-tuned for legal entities |
| Clause Detection | Done | Pattern-based clause extraction |
| PDF Generation | Done | ReportLab with structured output |
| REST API | Done | Full CRUD operations |
| Async Database | Done | SQLAlchemy async with Supabase/SQLite |
| CORS Middleware | Done | Frontend integration ready |
| Request Logging | Done | Comprehensive logging middleware |

### Infrastructure Features (Implemented)

| Feature | Status | Description |
|---------|--------|-------------|
| Caching Layer | Done | Redis/Mock cache with TTL |
| Vector Database | Done | Pinecone/ChromaDB/Mock support |
| LLM Integration | Done | OpenAI/LangChain/Mock support |
| Error Handling | Done | Global exception handlers |
| Input Validation | Done | Pydantic v2 schemas |

### ML Pipeline (Implemented)

| Component | Model | Fallback |
|-----------|-------|----------|
| Classifier | BERT (custom) | Keyword matching |
| NER | InLegalBERT | Regex patterns |
| Generator | GPT-2/Llama | Template generation |
| Recommender | Sentence-BERT | Rule-based rules |

## Project Structure

```
lexi-backend/
├── main.py                    # FastAPI application entry point
├── config.py                  # Environment configuration
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore
│
├── api/
│   ├── __init__.py
│   ├── routes.py             # All API endpoints
│   ├── deps.py               # Dependencies (DB session)
│   └── middleware.py         # Logging/Error middleware
│
├── core/
│   ├── __init__.py
│   ├── cache.py              # Caching layer (Redis/Mock)
│   ├── vector_db.py          # Vector DB (Pinecone/ChromaDB)
│   └── llm.py                # LLM integration (OpenAI/LangChain)
│
├── db/
│   ├── __init__.py
│   ├── database.py           # Async engine + sessions
│   ├── models.py             # SQLAlchemy ORM models
│   └── crud.py               # CRUD operations
│
├── schemas/
│   ├── __init__.py
│   └── schemas.py            # Pydantic request/response models
│
├── services/
│   ├── __init__.py
│   ├── classifier_service.py # Document classification
│   ├── ner_service.py        # Named entity recognition
│   ├── generator_service.py  # Text generation
│   ├── recommender_service.py# Clause recommendations
│   ├── pipeline_service.py   # Full 4-model pipeline
│   └── pdf_service.py        # PDF generation
│
├── utils/
│   ├── __init__.py
│   ├── model_loader.py       # Lazy model loading
│   └── fallbacks.py          # Fallback implementations
│
├── models/                    # ML model directories
│   ├── ner/
│   ├── classifier/
│   ├── generator/
│   └── recommender/
│
└── outputs/                   # Generated PDFs
```

## Quick Start

### Prerequisites

- Python 3.11+
- pip or poetry
- (Optional) Redis for caching
- (Optional) Supabase account for production DB

### Installation

```bash
# Clone the repository
git clone https://github.com/amanmogal/lexi-backend.git
cd lexi-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Access the API

- API Documentation: http://localhost:8000/docs
- ReDoc Documentation: http://localhost:8000/redoc
- Health Check: http://localhost:8000/api/health

## Configuration

All configuration is handled through environment variables in `.env`:

### Database Configuration

```bash
# Development (SQLite)
DATABASE_URL=sqlite+aiosqlite:///./legai.db

# Production (Supabase)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_DB_URL=postgresql://postgres:password@db.your-project.supabase.co:5432/postgres
```

### ML Model Configuration

```bash
MODEL_DEVICE=cpu              # or cuda
MODEL_MAX_LENGTH=512
MODEL_BATCH_SIZE=8

CLASSIFIER_MODEL_PATH=models/classifier
NER_MODEL_PATH=models/ner
GENERATOR_MODEL_PATH=models/generator
RECOMMENDER_MODEL_PATH=models/recommender
```

### Cache Configuration

```bash
CACHE_ENABLED=true
CACHE_TTL_SECONDS=3600
REDIS_URL=redis://localhost:6379/0
```

### Vector Database Configuration

```bash
VECTOR_DB_TYPE=mock           # mock, pinecone, chroma
VECTOR_DB_URL=api_key:environment
VECTOR_DB_COLLECTION=legal_documents
```

### LLM Configuration

```bash
LLM_PROVIDER=mock             # mock, openai, langchain
LLM_API_KEY=your-openai-api-key
LLM_MODEL=gpt-4
LLM_EMBEDDING_MODEL=text-embedding-3-small
```

## API Endpoints

### Health and Status

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Basic health check |
| GET | `/api/status` | Detailed system status |

### Document Processing

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/classify` | Classify document type |
| POST | `/api/ner` | Extract named entities |
| POST | `/api/generate` | Full pipeline (classify + NER + generate + PDF) |

### Document Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/documents` | List all documents |
| GET | `/api/documents/count` | Get document count |
| GET | `/api/documents/{id}` | Get specific document |
| GET | `/api/documents/{id}/pdf` | Download PDF |
| DELETE | `/api/documents/{id}` | Delete document |

### LLM Integration

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/llm/chat` | Chat with LLM |

### Vector Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/vector/search` | Search similar documents |

### Example Requests

```bash
# Classify a document
curl -X POST http://localhost:8000/api/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "This agreement is made between John Doe and ABC Corp..."}'

# Extract entities
curl -X POST http://localhost:8000/api/ner \
  -H "Content-Type: application/json" \
  -d '{"text": "Contract dated January 15, 2024 between Mr. Smith and XYZ Ltd for Rs. 500,000"}'

# Full pipeline
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This rental agreement...",
    "include_pdf": true,
    "custom_title": "Rental Agreement Analysis"
  }'
```

## Database Setup

### SQLite (Development)

Default configuration, no setup required. Database file created automatically.

### Supabase (Production)

1. Create a Supabase project at https://supabase.com
2. Get your project URL and keys from Settings > API
3. Get your database URL from Settings > Database > Connection string
4. Update `.env`:

```bash
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJ...
SUPABASE_DB_URL=postgresql://postgres.xxxxx:password@aws-0-region.pooler.supabase.com:6543/postgres
```

### Database Tables

#### documents

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| original_text | Text | Input document text |
| doc_type | String | Classified document type |
| classification_confidence | Float | Confidence score |
| entities | JSON | Extracted entities |
| clauses | JSON | Detected clauses |
| recommendations | JSON | AI recommendations |
| generated_text | Text | Generated output |
| pdf_path | String | Path to PDF file |
| status | String | Processing status |
| created_at | DateTime | Creation timestamp |

#### ner_requests

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| input_text | Text | Input text |
| entities | JSON | Extracted entities |
| model_used | String | Model identifier |
| processing_time_ms | Integer | Processing time |

#### classification_requests

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| input_text | Text | Input text |
| predicted_type | String | Predicted type |
| confidence | Float | Confidence score |
| model_used | String | Model identifier |

## ML Model Integration

### Adding Custom Models

1. Place your trained model in the appropriate directory:

```bash
# NER Model (InLegalBERT fine-tuned)
cp -r your_ner_model/ models/ner/

# Classifier Model (BERT)
cp -r your_classifier_model/ models/classifier/

# Generator Model (GPT-2/Llama)
cp -r your_generator_model/ models/generator/

# Recommender Model (Sentence-BERT)
cp -r your_recommender_model/ models/recommender/
```

2. Models are loaded lazily on first API call

3. If model is not available, fallback implementations are used

### Supported Entity Types

| Entity | Description |
|--------|-------------|
| PERSON | Names of individuals |
| ORG | Organizations and companies |
| DATE | Dates and time expressions |
| GPE | Geopolitical entities (locations) |
| MONEY | Monetary amounts |
| LAW | Legal references (Section, Act) |
| COURT | Court names |
| PARTY | Legal parties (Plaintiff, Defendant) |

### Supported Document Types

| Type | Description |
|------|-------------|
| contract | General contracts |
| legal_notice | Legal notices |
| court_filing | Court documents |
| legal_opinion | Legal opinions |
| affidavit | Affidavits |
| power_of_attorney | Power of attorney |
| will_testament | Wills and testaments |
| rental_agreement | Rental agreements |
| employment | Employment contracts |
| nda | Non-disclosure agreements |

## LLM Integration

The backend supports multiple LLM providers:

### OpenAI (Recommended)

```bash
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4
```

### LangChain

```bash
LLM_PROVIDER=langchain
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4
```

### Mock (Development)

```bash
LLM_PROVIDER=mock
```

### LLM Capabilities

- Document summarization
- Legal question answering
- Context-aware responses
- Embedding generation for vector search

## Vector Database

Used for semantic search and RAG (Retrieval-Augmented Generation):

### Pinecone (Production)

```bash
VECTOR_DB_TYPE=pinecone
VECTOR_DB_URL=your-api-key:us-east-1
```

### ChromaDB (Local)

```bash
VECTOR_DB_TYPE=chroma
VECTOR_DB_URL=./chroma_db
```

### Mock (Development)

```bash
VECTOR_DB_TYPE=mock
```

## Caching

### Redis (Production)

```bash
CACHE_ENABLED=true
REDIS_URL=redis://localhost:6379/0
```

### In-Memory (Development)

```bash
CACHE_ENABLED=true
REDIS_URL=
```

### Cache Features

- TTL-based expiration
- Automatic cache key generation
- Cache decorator for functions
- Fallback to memory cache

## Development Status

### Completed

- [x] FastAPI application structure
- [x] SQLAlchemy async database
- [x] Pydantic schemas for validation
- [x] CORS middleware for frontend
- [x] Request logging middleware
- [x] Error handling middleware
- [x] Document CRUD operations
- [x] Classification service with fallback
- [x] NER service with fallback
- [x] Generator service with fallback
- [x] Recommender service with fallback
- [x] PDF generation with ReportLab
- [x] Pipeline orchestration
- [x] Caching layer (Redis/Mock)
- [x] Vector DB framework (Pinecone/ChromaDB/Mock)
- [x] LLM integration framework (OpenAI/LangChain/Mock)
- [x] Supabase database support

### In Progress

- [ ] Fine-tuned NER model integration
- [ ] Fine-tuned classifier model integration
- [ ] Advanced clause analysis
- [ ] Document comparison

### Planned

- [ ] Multi-tenant support
- [ ] Rate limiting
- [ ] Authentication/Authorization
- [ ] WebSocket for real-time updates
- [ ] Batch processing
- [ ] Model versioning
- [ ] A/B testing for models
- [ ] Analytics dashboard

## Future Roadmap

### Phase 1: Core ML Models (Current)

- Fine-tune InLegalBERT for Indian legal documents
- Train custom classifier for document types
- Develop clause extraction model
- Build recommendation engine

### Phase 2: Advanced Features

- RAG-based document Q&A
- Multi-document analysis
- Precedent search
- Legal citation extraction

### Phase 3: Production Ready

- Horizontal scaling
- Load balancing
- Queue-based processing
- Background jobs

### Phase 4: Enterprise

- SSO integration
- Audit logging
- Data encryption
- Compliance features

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Contact

For questions or issues, please open a GitHub issue at:
https://github.com/amanmogal/lexi-backend/issues
