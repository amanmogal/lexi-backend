# Lexi Legal AI Backend

> A production-ready AI-powered backend for legal document analysis, classification, and generation. Built with FastAPI, designed for seamless ML model integration.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Overview

Lexi Legal AI Backend is a comprehensive solution for processing legal documents using machine learning. It provides:

- **Document Classification** - Automatically identify document types (contracts, notices, filings, etc.)
- **Named Entity Recognition** - Extract parties, dates, amounts, laws, courts from legal text
- **Clause Detection** - Identify and categorize key legal clauses
- **AI Recommendations** - Get suggestions for document improvements
- **PDF Generation** - Generate professional legal document summaries
- **LLM Integration** - Chat interface for legal Q&A
- **Vector Search** - Semantic similarity search across documents

---

## Quick Start

### Prerequisites

- Python 3.11 or higher
- pip package manager
- (Optional) Redis for caching
- (Optional) Supabase account for production database

### Installation

```bash
# Clone the repository
git clone https://github.com/amanmogal/lexi-backend.git
cd lexi-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Access Points

| Service | URL |
|---------|-----|
| API Documentation (Swagger) | http://localhost:8000/docs |
| Alternative Docs (ReDoc) | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/api/health |
| System Status | http://localhost:8000/api/status |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Application                      │
│                    (React / Vue / Mobile App)                   │
└─────────────────────────────────────────────────────────────────┘
                                │
                    HTTP REST API Calls
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend Server                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Routes     │  │  Middleware  │  │   Services   │          │
│  │  (API Layer) │  │ (CORS/Log)   │  │ (Processing) │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   Database   │ │    Cache     │ │  Vector DB   │ │   LLM API    │
│  (Supabase)  │ │   (Redis)    │ │  (Pinecone)  │ │   (OpenAI)   │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  ML Models   │ │  Embeddings  │ │   Storage    │ │    PDFs      │
│ (Transformers│ │   Storage    │ │   (Local)    │ │ (ReportLab)  │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
```

---

## Features

### Core Processing Pipeline

| Stage | Description | Model | Fallback |
|-------|-------------|-------|----------|
| Classification | Document type prediction | BERT-based classifier | Keyword matching |
| NER | Entity extraction | InLegalBERT fine-tuned | Regex patterns |
| Clause Detection | Legal clause identification | Pattern-based | Rule engine |
| Recommendations | Improvement suggestions | Sentence-BERT | Template rules |
| Generation | Text summarization | GPT-2/Llama | Template fill |
| PDF Export | Document formatting | ReportLab | N/A |

### Supported Entity Types

| Entity | Examples |
|--------|----------|
| PERSON | Mr. John Doe, Dr. Smith |
| ORG | ABC Corp Ltd, Supreme Court |
| DATE | January 15, 2024; 15/01/2024 |
| GPE | Mumbai, New Delhi, India |
| MONEY | Rs. 500,000; INR 5 Lakhs |
| LAW | Section 420 IPC; Contract Act 1872 |
| COURT | Bombay High Court; District Court |
| PARTY | Plaintiff, Defendant, Petitioner |

### Supported Document Types

| Type | Description |
|------|-------------|
| contract | General contracts and agreements |
| legal_notice | Legal notices and demands |
| court_filing | Court petitions and filings |
| legal_opinion | Legal opinions and advice |
| affidavit | Sworn affidavits |
| power_of_attorney | POA documents |
| will_testament | Wills and testaments |
| rental_agreement | Lease and rental agreements |
| employment | Employment contracts |
| nda | Non-disclosure agreements |

---

## API Reference

### Health and Status

```http
GET /api/health
GET /api/status
```

### Document Processing

```http
POST /api/classify     # Classify document type
POST /api/ner          # Extract named entities
POST /api/generate     # Full pipeline processing
```

### Document Management

```http
GET    /api/documents         # List all documents
GET    /api/documents/count   # Get document count
GET    /api/documents/{id}    # Get specific document
GET    /api/documents/{id}/pdf # Download PDF
DELETE /api/documents/{id}    # Delete document
```

### LLM Integration

```http
POST /api/llm/chat      # Chat with LLM
POST /api/vector/search # Semantic search
```

### Example: Full Pipeline

```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This Rental Agreement is made on January 15, 2024 between Mr. Rajesh Kumar (Landlord) and TechCorp Solutions Pvt Ltd (Tenant) for premises at Mumbai for a monthly rent of Rs. 50,000...",
    "include_pdf": true,
    "custom_title": "Rental Agreement Analysis"
  }'
```

**Response:**

```json
{
  "document_id": 1,
  "doc_type": "rental_agreement",
  "classification_confidence": 92,
  "entities": [
    {"text": "Mr. Rajesh Kumar", "label": "PERSON", "start": 55, "end": 71},
    {"text": "TechCorp Solutions Pvt Ltd", "label": "ORG", "start": 85, "end": 111},
    {"text": "January 15, 2024", "label": "DATE", "start": 37, "end": 53},
    {"text": "Rs. 50,000", "label": "MONEY", "start": 185, "end": 195}
  ],
  "clauses": [
    {"clause_type": "payment", "text": "monthly rent of Rs. 50,000", "importance": "high"}
  ],
  "recommendations": [
    {"category": "review", "suggestion": "Include security deposit terms", "priority": "high"}
  ],
  "generated_text": "...",
  "pdf_url": "/outputs/legal_doc_abc123.pdf",
  "status": "completed"
}
```

---

## Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```bash
# Application
DEBUG=true

# Database (Development - SQLite)
DATABASE_URL=sqlite+aiosqlite:///./legai.db

# Database (Production - Supabase)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_DB_URL=postgresql://postgres:password@db.your-project.supabase.co:5432/postgres

# ML Models
MODEL_DEVICE=cpu                    # or cuda for GPU
MODEL_MAX_LENGTH=512
CLASSIFIER_MODEL_PATH=models/classifier
NER_MODEL_PATH=models/ner
GENERATOR_MODEL_PATH=models/generator
RECOMMENDER_MODEL_PATH=models/recommender

# Caching
CACHE_ENABLED=true
CACHE_TTL_SECONDS=3600
REDIS_URL=redis://localhost:6379/0   # Leave empty for in-memory cache

# Vector Database
VECTOR_DB_TYPE=mock                  # mock, pinecone, or chroma
VECTOR_DB_URL=your-api-key:region
VECTOR_DB_COLLECTION=legal_documents

# LLM Integration
LLM_PROVIDER=mock                    # mock, openai, or langchain
LLM_API_KEY=your-openai-api-key
LLM_MODEL=gpt-4
LLM_EMBEDDING_MODEL=text-embedding-3-small

# File Storage
OUTPUT_DIR=outputs
```

---

## Project Structure

```
lexi-backend/
├── main.py                    # Application entry point
├── config.py                  # Configuration management
├── requirements.txt           # Python dependencies
│
├── api/                       # API Layer
│   ├── routes.py             # API endpoints
│   ├── deps.py               # Dependencies
│   └── middleware.py         # Request/Response middleware
│
├── core/                      # Core Infrastructure
│   ├── cache.py              # Caching layer (Redis/Memory)
│   ├── vector_db.py          # Vector database integration
│   └── llm.py                # LLM provider integration
│
├── db/                        # Database Layer
│   ├── database.py           # Async engine setup
│   ├── models.py             # SQLAlchemy ORM models
│   └── crud.py               # Database operations
│
├── schemas/                   # Data Models
│   └── schemas.py            # Pydantic schemas
│
├── services/                  # Business Logic
│   ├── classifier_service.py # Document classification
│   ├── ner_service.py        # Named entity recognition
│   ├── generator_service.py  # Text generation
│   ├── recommender_service.py# Recommendations
│   ├── pipeline_service.py   # Pipeline orchestration
│   └── pdf_service.py        # PDF generation
│
├── utils/                     # Utilities
│   ├── model_loader.py       # ML model loading
│   └── fallbacks.py          # Fallback implementations
│
├── models/                    # ML Model Storage
│   ├── ner/
│   ├── classifier/
│   ├── generator/
│   └── recommender/
│
└── outputs/                   # Generated PDFs
```

---

## Database Schema

### Documents Table

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| original_text | Text | Input document text |
| doc_type | String | Classified document type |
| classification_confidence | Float | Confidence percentage |
| entities | JSON | Extracted entities |
| clauses | JSON | Detected clauses |
| recommendations | JSON | AI recommendations |
| generated_text | Text | Generated summary |
| pdf_path | String | Path to PDF file |
| status | String | Processing status |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

### NER Requests Table

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| input_text | Text | Input text for NER |
| entities | JSON | Extracted entities |
| model_used | String | Model identifier |
| processing_time_ms | Integer | Processing time |
| created_at | DateTime | Request timestamp |

---

## Infrastructure Components

### Caching Layer

- **Production**: Redis with configurable TTL
- **Development**: In-memory cache with automatic expiration
- **Features**: Decorator support, automatic key generation

### Vector Database

- **Pinecone**: Cloud-hosted, production-ready
- **ChromaDB**: Local persistent storage
- **Mock**: In-memory for development

### LLM Integration

- **OpenAI**: GPT-4, GPT-3.5-turbo support
- **LangChain**: Advanced prompt engineering
- **Mock**: Template-based responses for demo

---

## Development Status

### Completed Features

- [x] FastAPI application with async support
- [x] SQLAlchemy async database layer
- [x] Supabase PostgreSQL integration
- [x] Redis caching layer
- [x] Vector database framework
- [x] LLM integration framework
- [x] Document classification service
- [x] Named entity recognition service
- [x] Clause detection and analysis
- [x] AI recommendation engine
- [x] PDF generation with ReportLab
- [x] CORS middleware for frontend
- [x] Request logging middleware
- [x] Error handling middleware
- [x] Complete REST API (10+ endpoints)

### In Development

- [ ] Fine-tuned NER model (InLegalBERT)
- [ ] Custom classifier model (BERT-based)
- [ ] Advanced clause analysis
- [ ] Document comparison feature

### Planned Features

- [ ] User authentication (JWT)
- [ ] Rate limiting
- [ ] Background job processing (Celery)
- [ ] WebSocket support
- [ ] Multi-tenant support
- [ ] Audit logging
- [ ] Analytics dashboard

---

## Testing the Demo

The backend runs in **demo mode** out of the box with all fallback implementations enabled. No ML models are required for basic functionality.

### Demo Features Available

1. **Document Classification** - Keyword-based matching
2. **Entity Extraction** - Regex pattern matching
3. **Clause Detection** - Rule-based identification
4. **Recommendations** - Template-based suggestions
5. **PDF Generation** - Full ReportLab output

### For Production

To enable ML-powered features:

1. Place trained models in `models/` directories
2. Configure Supabase database URL
3. Add OpenAI API key for LLM features
4. Configure Redis for caching
5. Set up Pinecone for vector search

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Support

For issues and feature requests, please use the [GitHub Issues](https://github.com/amanmogal/lexi-backend/issues) page.

---

## Acknowledgments

- FastAPI framework by Tiangolo
- Hugging Face Transformers
- ReportLab for PDF generation
- Supabase for database hosting
- OpenAI for LLM capabilities
