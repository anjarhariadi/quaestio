# Feature: Phase 1 — Backend Core + Production RAG Pipeline

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

---

## Feature Description

Transform the validated prototype RAG pipeline from `backend/rag/notebooks/langchain_multimodal.ipynb` into a production-grade FastAPI backend with:
- Qdrant (replacing ChromaDB) as the vector store
- PostgreSQL with `PostgresByteStore` (replacing `InMemoryStore`) as the docstore for `MultiVectorRetriever`
- Ollama local LLM/embeddings (llama3.2:3b, llava:7b, qwen3-embedding:0.6b)
- JWT-based admin authentication
- RESTful API endpoints for document management and chat

---

## User Story

As a **developer** building Quaestio,  
I want to **port the notebook RAG pipeline to a production FastAPI backend with Qdrant + PostgreSQL**,  
So that **the system is persistent, scalable, and ready for frontend integration**.

---

## Problem Statement

The current RAG pipeline exists only as a Jupyter notebook with:
1. `ChromaDB` (embedded) — loses data on restart, not production-grade
2. `InMemoryStore` — all docstore data lost on restart
3. No API layer — cannot be called by frontend
4. No authentication — admin endpoints would be public
5. No persistent storage for document metadata (status, filenames, etc.)

---

## Solution Statement

Build a FastAPI backend that:
1. Ports the notebook's `MultiVectorRetriever` pipeline to use **Qdrant** (vector store) + **PostgreSQL `PostgresByteStore`** (docstore)
2. Exposes RESTful endpoints for document upload, chat, and admin operations
3. Protects admin endpoints with JWT authentication
4. Stores document metadata in PostgreSQL (`documents` table)
5. Containerizes all services via Docker Compose (Ollama, Qdrant, PostgreSQL, Backend)

---

## Feature Metadata

**Feature Type**: New Capability  
**Estimated Complexity**: High  
**Primary Systems Affected**: `backend/app/`, `backend/rag/`, `backend/db/`, Docker infrastructure  
**Dependencies**: FastAPI, LangChain, Qdrant, PostgreSQL, Ollama, PyJWT, pwdlib, SQLAlchemy  

---

## CONTEXT REFERENCES

### Relevant Codebase Files — YOU MUST READ THESE BEFORE IMPLEMENTING!

- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/notebooks/langchain_multimodal.ipynb` (lines 200-240) — **WHY**: Validated RAG pipeline with `partition_pdf`, `MultiVectorRetriever`, summarization chain, and multimodal RAG chain patterns to port
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/notebooks/langchain_multimodal.ipynb` (lines 800-852) — **WHY**: Qdrant + `MultiVectorRetriever` initialization pattern with `OllamaEmbeddings(qwen3-embedding:0.6b)`
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/notebooks/langchain_multimodal.ipynb` (lines 1194-1268) — **WHY**: `parse_docs()`, `build_prompt()`, and RAG chain with multimodal support
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/pipeline/file_loader.py` (lines 1-80) — **WHY**: `FileLoader` class structure, file type dispatch pattern, DOCX/PDF/TXT/MD loading to mirror
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/pipeline/store.py` (lines 1-44) — **WHY**: `ChromaDBStore` class pattern to reference when building Qdrant equivalent
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/pipeline/embeder.py` (lines 1-32) — **WHY**: Custom `SentenceTransformerEmbedder` for LlamaIndex; we'll use `OllamaEmbeddings` instead for LangChain
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/rag/pipeline/data_ingestion.py` (lines 1-65) — **WHY**: LlamaIndex-based pipeline to be replaced; shows file loading → node creation → vector store pattern
- `/home/alphaleonis/Dev/Project/Learn/quaestio/backend/data/raw/` — **WHY**: Test documents (PDF, DOCX, MD) for validation
- `/home/alphaleonis/Dev/Project/Learn/quaestio/PRD.md` (lines 1-100) — **WHY**: Full requirements, API spec, tech stack, and success criteria

### New Files to Create

- `backend/app/main.py` — FastAPI entry point, CORS middleware, error handlers
- `backend/app/core/config.py` — Pydantic Settings for environment variables
- `backend/app/core/security.py` — JWT creation, password hashing, auth dependencies
- `backend/app/core/deps.py` — FastAPI `Depends()` for current admin user
- `backend/app/api/auth.py` — `POST /api/auth/login`
- `backend/app/api/documents.py` — Document upload, list, delete, reprocess endpoints
- `backend/app/api/chat.py` — `POST /api/chat` (public) + `POST /api/admin/chat` (with sources)
- `backend/app/api/admin.py` — `GET /api/admin/stats`
- `backend/app/rag/ingestion.py` — Document ingestion using `unstructured` (ported from notebook)
- `backend/app/rag/summarizer.py` — Text/table/images summarization (ported from notebook)
- `backend/app/rag/embeddings.py` — `OllamaEmbeddings(qwen3-embedding:0.6b)`
- `backend/app/rag/retriever.py` — Qdrant + PostgresByteStore `MultiVectorRetriever`
- `backend/app/rag/pipeline.py` — Full RAG chain (ported from notebook, updated for Qdrant)
- `backend/app/rag/models.py` — Ollama LLM initialization (`llama3.2:3b`, `llava:7b`)
- `backend/app/db/session.py` — SQLAlchemy engine + session maker
- `backend/app/db/models/document.py` — `Document` table (id, filename, status, metadata)
- `backend/app/db/models/user.py` — Admin `User` table (id, username, password_hash)
- `docker-compose.yml` — Ollama + Qdrant + PostgreSQL + Backend services
- `backend/Dockerfile` — Python container for FastAPI app (uses `uv`)
- `backend/pyproject.toml` — Project dependencies (managed by `uv`)
- `backend/uv.lock` — Locked dependencies (reproducible builds)
- `.env` — Environment variables template

### Relevant Documentation YOU SHOULD READ BEFORE IMPLEMENTING!

- [LangChain QdrantVectorStore Docs](https://python.langchain.com/docs/integrations/vectorstores/qdrant/)
  - Specific section: Initialization with Ollama embeddings
  - Why: Required for replacing ChromaDB with Qdrant in the RAG pipeline

- [LangChain MultiVectorRetriever Docs](https://reference.langchain.com/python/langchain-classic/retrievers/multi_vector/MultiVectorRetriever)
  - Specific section: `byte_store` parameter for persistent docstore
  - Why: Shows how to use `PostgresByteStore` instead of `InMemoryStore`

- [Qdrant Quick Start](https://qdrant.tech/documentation/quick-start/)
  - Specific section: Docker deployment + REST API
  - Why: Needed for `docker-compose.yml` Qdrant service setup

- [FastAPI Security (JWT)](https://fastapi.tiangolo.com/tutorial/security/)
  - Specific section: OAuth2PasswordBearer + JWT
  - Why: Pattern for `security.py` and protected routes

- [FastAPI CORS Middleware](https://fastapi.tiangolo.com/tutorial/cors/)
  - Specific section: `add_middleware` with explicit origins
  - Why: Required for frontend-backend communication

- [SQLAlchemy 2.0 Tutorial](https://docs.sqlalchemy.org/en/20/orm/tutorial.html)
  - Specific section: Engine, session, and model definitions
  - Why: Pattern for `db/session.py` and models

- [unstructured Documentation](https://unstructured.io/docs/introduction)
  - Specific section: `partition_pdf` with `hi_res` strategy + image extraction
  - Why: Port notebook ingestion pattern to production code

- [Ollama Python Library](https://github.com/ollama/ollama-python)
  - Specific section: `ChatOllama` and `OllamaEmbeddings` initialization
  - Why: Required for LLM and embedding models in `models.py` and `embeddings.py`

### Patterns to Follow

**File Loading Pattern** (from `backend/rag/pipeline/file_loader.py:54-78`):
```python
FILE_LOADERS = {
    ".pdf": self._load_pdf,
    ".md": self._load_markdown,
    ".txt": self._load_txt,
    ".docx": self._load_docx,
    ".doc": self._load_docx"
}

def load(self):
    contents = []
    for file_path in self.file_paths:
        ext = file_path.suffix.lower()
        if ext in FILE_LOADERS:
            contents.append({
                "content": FILE_LOADERS[ext](file_path),
                "source": file_path.name,
                "path": str(file_path.resolve())
            })
    return contents
```

**RAG Pipeline Pattern** (from `langchain_multimodal.ipynb:226-241`):
```python
from unstructured.partition.pdf import partition_pdf

chunks = partition_pdf(
    filename=file_path_pdf,
    languages=["en", "id"],
    infer_table_structure=True,
    strategy="hi_res",
    extract_image_block_types=["Image"],
    extract_image_block_to_payload=True,
    chunking_strategy="by_title",
    max_characters=10000,
    combine_text_under_n_chars=2000,
    new_after_n_chars=6000,
)
```

**MultiVectorRetriever Pattern** (from `langchain_multimodal.ipynb:836-851`):
```python
from langchain_chroma import Chroma
from langchain_core.stores import InMemoryStore
from langchain_ollama import OllamaEmbeddings
from langchain.retrievers.multi_vector import MultiVectorRetriever

vectorstore = Chroma(
    collection_name="multi_modal_rag",
    embedding_function=OllamaEmbeddings(model="qwen3-embedding:0.6b")
)
store = InMemoryStore()
id_key = "doc_id"

retriever = MultiVectorRetriever(
    vectorstore=vectorstore,
    docstore=store,
    id_key=id_key,
)
```

**Naming Conventions:**
- Python: `snake_case` for files, functions, variables; `PascalCase` for classes
- Environment vars: `UPPER_SNAKE_CASE`
- API endpoints: `kebab-case` in URL paths (e.g., `/api/documents`)
- Pydantic models: `PascalCase` with `BaseModel`

**Error Handling:**
- FastAPI `HTTPException` with appropriate status codes
- Custom exception handlers via `@app.exception_handler()`
- Consistent error response format: `{"detail": "message"}`

**Logging Pattern:**
- Use Python `logging` module
- Structured logs with context (document ID, user ID, etc.)
- Log levels: DEBUG (dev), INFO (production flow), ERROR (exceptions)

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation (Infrastructure & Config)

Set up Docker infrastructure, environment config, and database models.

#### Tasks:

**CREATE `docker-compose.yml`** (at project root `/home/alphaleonis/Dev/Project/Learn/quaestio/`)

- **IMPLEMENT**: Multi-service Docker Compose with 5 services
- **PATTERN**: Research findings show Qdrant `v1.14.x` (pinned), PostgreSQL `16`, Ollama `latest`
- **IMPORTS**: N/A (YAML file)
- **GOTCHA**: Qdrant needs `prefer_grpc=True` for Python client; PostgreSQL passwords must match `POSTGRES_URL`
- **VALIDATE**: `docker compose config` (validates YAML syntax)

```yaml
version: '3.8'
services:
  ollama:
    image: ollama/ollama:latest
    container_name: quaestio_ollama
    restart: unless-stopped
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    entrypoint: >
      sh -c "ollama serve &
      sleep 5 &&
      ollama pull llama3.2:3b &&
      ollama pull llava:7b &&
      ollama pull qwen3-embedding:0.6b &&
      wait"

  qdrant:
    image: qdrant/qdrant:v1.14.0
    container_name: quaestio_qdrant
    restart: unless-stopped
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage
    environment:
      - QDRANT__SERVICE__API_KEY=${QDRANT_API_KEY:-}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/healthz"]
      interval: 30s
      timeout: 10s
      retries: 3

  postgres:
    image: postgres:16
    container_name: quaestio_postgres
    restart: unless-stopped
    ports:
      - "5432:5432"
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-quaestio}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-secure_password_here}
      POSTGRES_DB: ${POSTGRES_DB:-quaestio}
    volumes:
      - pg_data:/var/lib/postgresql/data

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: quaestio_backend
    restart: unless-stopped
    ports:
      - "8000:8000"
    depends_on:
      ollama:
        condition: service_started
      qdrant:
        condition: service_healthy
      postgres:
        condition: service_started
    environment:
      - JWT_SECRET_KEY=${JWT_SECRET_KEY:-change_me_in_production_32chars_min}
      - POSTGRES_URL=postgresql://${POSTGRES_USER:-quaestio}:${POSTGRES_PASSWORD:-secure_password_here}@postgres:5432/${POSTGRES_DB:-quaestio}
      - QDRANT_URL=http://qdrant:6333
      - OLLAMA_BASE_URL=http://ollama:11434
      - ALLOWED_ORIGINS=http://localhost:3000
      - DEBUG=True
    volumes:
      - ./backend:/app
      - ./backend/data:/app/data

volumes:
  ollama_data:
  qdrant_data:
  pg_data:
```

**CREATE `backend/Dockerfile`**

- **IMPLEMENT**: Python 3.14 slim with `uv` package manager + system deps for `unstructured`
- **PATTERN**: Install `uv` via curl, then `uv sync` to install deps from `pyproject.toml`
- **IMPORTS**: N/A (Dockerfile)
- **GOTCHA**: `unstructured[all-docs]` requires system libraries; use `apt-get install -y poppler-utils tesseract-ocr libmagic-dev`
- **VALIDATE**: `docker build -t quaestio_backend ./backend`

```dockerfile
FROM python:3.14-slim

WORKDIR /app

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# System dependencies for unstructured
RUN apt-get update && apt-get install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-ind \
    libmagic-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy project files and sync dependencies with uv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY . .

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Note**: `uv.lock` is auto-generated by `uv sync`. Copy both `pyproject.toml` and `uv.lock` to Docker for reproducible builds.

**CREATE `backend/requirements.txt`**

- **IMPLEMENT**: All Python dependencies for Phase 1
- **PATTERN**: Group by category (FastAPI, LangChain, Database, Auth, etc.)
- **IMPORTS**: N/A
- **GOTCHA**: `langchain-qdrant` not `langchain-community.vectorstores.qdrant`; `psycopg2-binary` for PostgreSQL; `langchain-postgres` for `PostgresByteStore`
- **VALIDATE**: `pip install -r backend/requirements.txt`

```txt
# FastAPI
fastapi>=0.115.0
uvicorn[standard]>=0.34.0
python-multipart>=0.0.9

# Environment & Config
pydantic-settings>=2.0.0

# Auth
PyJWT>=2.8.0
pwdlib[bcrypt]>=0.4.0

# LangChain
langchain>=0.3.0
langchain-core>=0.3.0
langchain-community>=0.3.0
langchain-ollama>=0.2.0

# Vector Store
langchain-qdrant>=0.1.0
qdrant-client>=1.10.0

# Database
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
langchain-postgres>=0.1.0

# Document Processing
unstructured[all-docs]>=0.11.0
langchain-unstructured>=0.1.0

# Utilities
python-dotenv>=1.0.0
```

**CREATE `.env`** (at project root)

- **IMPLEMENT**: Environment variables template
- **PATTERN**: `UPPER_SNAKE_CASE`, secure defaults with comments
- **IMPORTS**: N/A
- **GOTCHA**: `JWT_SECRET_KEY` must be 32+ chars; generate with `openssl rand -hex 32`
- **VALIDATE**: `cat .env` (verify format)

```bash
# JWT Auth
JWT_SECRET_KEY=change_me_in_production_32chars_min_1234567890
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# PostgreSQL
POSTGRES_USER=quaestio
POSTGRES_PASSWORD=secure_password_here
POSTGRES_DB=quaestio
POSTGRES_URL=postgresql://quaestio:secure_password_here@localhost:5432/quaestio

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=

# Ollama
OLLAMA_BASE_URL=http://localhost:11434

# App
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
MAX_FILE_SIZE_MB=50
```

**CREATE `backend/app/core/config.py`**

- **IMPLEMENT**: Pydantic Settings for validated environment variables
- **PATTERN**: `class Settings(BaseSettings)` with `model_config = SettingsConfigDict(env_file=".env")`
- **IMPORTS**: `from pydantic_settings import BaseSettings, SettingsConfigDict`
- **GOTCHA**: `env_file` path relative to working directory; use `lru_cache` for singleton
- **VALIDATE**: `python -c "from app.core.config import get_settings; s = get_settings(); print(s.JWT_SECRET_KEY)"`

```python
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # PostgreSQL
    POSTGRES_URL: str
    POSTGRES_USER: str = "quaestio"
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = "quaestio"

    # Qdrant
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str | None = None

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # App
    DEBUG: bool = False
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    MAX_FILE_SIZE_MB: int = 50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"  # Ignore extra env vars
    )

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

**CREATE `backend/app/db/session.py`**

- **IMPLEMENT**: SQLAlchemy engine and session maker
- **PATTERN**: `create_engine()` with `pool_pre_ping=True` for connection health
- **IMPORTS**: `from sqlalchemy import create_engine, MetaData; from sqlalchemy.orm import sessionmaker, scoped_session`
- **GOTCHA**: Use `NullPool` for SQLite, `pool_size` for PostgreSQL; call `create_tables()` on startup
- **VALIDATE**: `python -c "from app.db.session import engine; print(engine)"`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from app.core.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.POSTGRES_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)

SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**CREATE `backend/app/db/models/__init__.py`**

- **IMPLEMENT**: Expose all models and `Base` metadata
- **PATTERN**: Import models here so they register with `Base.metadata`
- **IMPORTS**: `from sqlalchemy.orm import declarative_base; Base = declarative_base()`
- **GOTCHA**: Models must be imported AFTER `Base` definition for proper registration
- **VALIDATE**: `python -c "from app.db.models import Base; print(Base.metadata.tables)"`

```python
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import models after Base to register them
from app.db.models.document import Document  # noqa: F401
from app.db.models.user import User  # noqa: F401

def create_tables():
    Base.metadata.create_all(bind=engine)
```

**CREATE `backend/app/db/models/document.py`**

- **IMPLEMENT**: `Document` table for tracking uploaded documents
- **PATTERN**: `id` (UUID PK), `filename`, `status` (enum: uploaded/processing/ready/failed), `metadata_json`
- **IMPORTS**: `from sqlalchemy import Column, String, DateTime, Enum; from sqlalchemy.dialects.postgresql import UUID`
- **GOTCHA**: PostgreSQL `UUID` needs `as_uuid=True`; `metadata_json` use `Text` or `JSONB`
- **VALIDATE**: `python -c "from app.db.models.document import Document; print(Document.__table__)"`

```python
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.models import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(String(50), nullable=False, default="uploaded")
    chunk_count = Column(String(50), nullable=True)
    metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename}, status={self.status})>"
```

**CREATE `backend/app/db/models/user.py`**

- **IMPLEMENT**: Admin `User` table for JWT authentication
- **PATTERN**: `id`, `username` (unique), `password_hash`, `is_active`, `created_at`
- **IMPORTS**: `from sqlalchemy import Column, String, Boolean, DateTime`
- **GOTCHA**: Store only hashed passwords; `username` should have unique constraint
- **VALIDATE**: `python -c "from app.db.models.user import User; print(User.__table__)"`

```python
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.db.models import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"
```

---

### Phase 2: Core RAG Pipeline (Production-Grade)

Port notebook pipeline to production modules with Qdrant + PostgreSQL.

#### Tasks:

**CREATE `backend/app/rag/ingestion.py`**

- **IMPLEMENT**: Document ingestion using `unstructured` (ported from notebook cells 200-241)
- **PATTERN**: Extract text, tables (as HTML), images (as base64); return structured output
- **IMPORTS**: `from unstructured.partition.pdf import partition_pdf; from unstructured.partition.docx import partition_docx`
- **GOTCHA**: `extract_image_block_to_payload=True` stores images as base64; `languages=["en", "id"]` for bilingual docs
- **VALIDATE**: `python -c "from app.rag.ingestion import ingest_document; print('OK')"` with a test PDF

```python
from pathlib import Path
from typing import List, Dict, Any
from unstructured.partition.pdf import partition_pdf
from unstructured.partition.docx import partition_docx
from unstructured.partition.text import partition_text
from unstructured.partition.md import partition_md

def ingest_document(file_path: str) -> Dict[str, Any]:
    """Ingest document and return texts, tables, images."""
    path = Path(file_path)
    ext = path.suffix.lower()

    texts, tables, images = [], [], []

    if ext == ".pdf":
        chunks = partition_pdf(
            filename=str(path),
            languages=["en", "id"],
            infer_table_structure=True,
            strategy="hi_res",
            extract_image_block_types=["Image"],
            extract_image_block_to_payload=True,
            chunking_strategy="by_title",
            max_characters=10000,
            combine_text_under_n_chars=2000,
            new_after_n_chars=6000,
        )
        # Separate elements
        for chunk in chunks:
            chunk_type = str(type(chunk))
            if "Table" in chunk_type:
                tables.append(chunk)
            elif "Image" in chunk_type:
                images.append(chunk.metadata.image_base64 if hasattr(chunk.metadata, 'image_base64') else None)
            elif "CompositeElement" in chunk_type:
                texts.append(chunk)

    elif ext in [".docx", ".doc"]:
        chunks = partition_docx(
            filename=str(path),
            languages=["en", "id"],
        )
        texts = [c for c in chunks if "CompositeElement" in str(type(c))]

    elif ext == ".md":
        chunks = partition_md(filename=str(path))
        texts = chunks
    elif ext == ".txt":
        chunks = partition_text(filename=str(path))
        texts = chunks
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    return {
        "texts": texts,
        "tables": tables,
        "images": [img for img in images if img],
        "source": path.name,
    }
```

**CREATE `backend/app/rag/summarizer.py`**

- **IMPLEMENT**: Summarization for text/tables (llama3.2) and images (llava)
- **PATTERN**: LangChain `ChatPromptTemplate | ChatOllama | StrOutputParser()` chain
- **IMPORTS**: `from langchain_ollama import ChatOllama; from langchain_core.prompts import ChatPromptTemplate`
- **GOTCHA**: Image summarization needs `llava:7b`; text summarization uses `llama3.2:3b`; notebook used `gpt-4o-mini` which is replaced
- **VALIDATE**: `python -c "from app.rag.summarizer import summarize_texts; print('OK')"`

```python
from typing import List
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

def get_text_summarizer():
    prompt = ChatPromptTemplate.from_template("""
You are an assistant tasked with summarizing tables and text.
Give a concise summary of the table or text.

Respond only with the summary, no additional comment.
Do not start your message by saying "Here is a summary" or anything like that.
Just give the summary as it is.

Table or text chunk: {element}
""")
    model = ChatOllama(temperature=0.5, model="llama3.2:3b", base_url="http://ollama:11434")
    return {"element": lambda x: x} | prompt | model | StrOutputParser()

def get_image_summarizer():
    prompt = ChatPromptTemplate.from_messages([
        ("user", [
            {"type": "text", "text": "Describe the image in detail. Be specific about charts, graphs, or diagrams."},
            {"type": "image_url", "image_url": {"url": "{image}"}}
        ])
    ])
    model = ChatOllama(temperature=0.5, model="llava:7b", base_url="http://ollama:11434")
    return {"image": lambda x: x} | prompt | model | StrOutputParser()

async def summarize_texts(texts: List[str], max_concurrency: int = 3) -> List[str]:
    chain = get_text_summarizer()
    return await chain.abatch(texts, {"max_concurrency": max_concurrency})

async def summarize_tables(tables: List) -> List[str]:
    # Convert tables to HTML text for summarization
    table_html = [t.metadata.text_as_html for t in tables if hasattr(t.metadata, 'text_as_html')]
    return await summarize_texts(table_html)

async def summarize_images(images: List[str]) -> List[str]:
    chain = get_image_summarizer()
    image_urls = [f"data:image/jpeg;base64,{img}" for img in images]
    return await chain.abatch(image_urls, {"max_concurrency": max_concurrency})
```

**CREATE `backend/app/rag/embeddings.py`**

- **IMPLEMENT**: Ollama embeddings initialization
- **PATTERN**: `OllamaEmbeddings(model="qwen3-embedding:0.6b", base_url=...)`
- **IMPORTS**: `from langchain_ollama import OllamaEmbeddings`
- **GOTCHA**: Notebook used `qwen3-embedding:0.6b`; ensure model is pulled in Ollama
- **VALIDATE**: `python -c "from app.rag.embeddings import get_embeddings; e = get_embeddings(); print(e)"`

```python
from langchain_ollama import OllamaEmbeddings
from app.core.config import get_settings

def get_embeddings() -> OllamaEmbeddings:
    settings = get_settings()
    return OllamaEmbeddings(
        model="qwen3-embedding:0.6b",
        base_url=settings.OLLAMA_BASE_URL,
    )
```

**CREATE `backend/app/rag/retriever.py`** ★ KEY MIGRATION FILE

- **IMPLEMENT**: Qdrant + PostgreSQL `PostgresByteStore` for `MultiVectorRetriever`
- **PATTERN**: Replace `ChromaDB` + `InMemoryStore` with `QdrantVectorStore` + `PostgresByteStore`
- **IMPORTS**: `from langchain_qdrant import QdrantVectorStore; from langchain_postgres import PostgresByteStore`
- **GOTCHA**: `PostgresByteStore` uses `connection_string` not `url`; `byte_store` param in `MultiVectorRetriever` not `docstore`
- **VALIDATE**: `python -c "from app.rag.retriever import init_retriever; r = init_retriever(); print(r)"`

```python
import uuid
from typing import List, Dict, Any
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_postgres import PostgresByteStore
from langchain_ollama import OllamaEmbeddings
from langchain.retrievers.multi_vector import MultiVectorRetriever
from langchain_core.documents import Document
from app.core.config import get_settings

def init_retriever(collection_name: str = "multi_modal_rag"):
    settings = get_settings()

    # 1. Qdrant Vector Store (for summaries)
    embeddings = get_embeddings()
    vectorstore = QdrantVectorStore(
        collection_name=collection_name,
        embedding=embeddings,
        url=settings.QDRANT_URL,
        retrieval_mode=RetrievalMode.DENSE,
    )

    # 2. PostgreSQL Byte Store (for original documents)
    store = PostgresByteStore(
        connection_string=settings.POSTGRES_URL,
        collection_name=f"{collection_name}_docstore",
    )

    # 3. MultiVectorRetriever
    retriever = MultiVectorRetriever(
        vectorstore=vectorstore,
        byte_store=store,  # Note: byte_store not docstore for persistent storage
        id_key="doc_id",
        search_kwargs={"k": 5}
    )
    return retriever

async def add_documents_to_retriever(
    retriever,
    texts: List,
    text_summaries: List[str],
    tables: List = None,
    table_summaries: List[str] = None,
    images: List[str] = None,
    image_summaries: List[str] = None,
):
    """Add documents with summaries to retriever."""
    # Add text summaries
    if text_summaries:
        doc_ids = [str(uuid.uuid4()) for _ in texts]
        summary_texts = [
            Document(page_content=summary, metadata={"doc_id": doc_ids[i]})
            for i, summary in enumerate(text_summaries)
        ]
        retriever.vectorstore.add_documents(summary_texts)
        retriever.byte_store.mset(list(zip(doc_ids, [t.text.encode() for t in texts])))

    # Add table summaries
    if tables and table_summaries:
        table_ids = [str(uuid.uuid4()) for _ in tables]
        summary_tables = [
            Document(page_content=summary, metadata={"doc_id": table_ids[i]})
            for i, summary in enumerate(table_summaries)
        ]
        retriever.vectorstore.add_documents(summary_tables)
        retriever.byte_store.mset(list(zip(table_ids, [str(t).encode() for t in tables])))

    # Add image summaries
    if images and image_summaries:
        img_ids = [str(uuid.uuid4()) for _ in images]
        summary_imgs = [
            Document(page_content=summary, metadata={"doc_id": img_ids[i]})
            for i, summary in enumerate(image_summaries)
        ]
        retriever.vectorstore.add_documents(summary_imgs)
        retriever.byte_store.mset(list(zip(img_ids, [img.encode() for img in images])))
```

**CREATE `backend/app/rag/models.py`**

- **IMPLEMENT**: Ollama LLM initialization for RAG generation
- **PATTERN**: `ChatOllama(model="llama3.2:3b", base_url=...)` for text; `llava:7b` for multimodal
- **IMPORTS**: `from langchain_ollama import ChatOllama`
- **GOTCHA**: `temperature=0` for factual responses; notebook used `llama3.2:3b` for both text and RAG
- **VALIDATE**: `python -c "from app.rag.models import get_llm; print(get_llm())"`

```python
from langchain_ollama import ChatOllama
from app.core.config import get_settings

def get_llm(model: str = "llama3.2:3b"):
    settings = get_settings()
    return ChatOllama(
        model=model,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0,  # Deterministic for factual RAG
    )
```

**CREATE `backend/app/rag/pipeline.py`** ★ MAIN RAG CHAIN

- **IMPLEMENT**: Full RAG chain with multimodal support (ported from notebook cells 1194-1268)
- **PATTERN**: `parse_docs() | build_prompt() | llm | StrOutputParser()`
- **IMPORTS**: `from langchain_core.runnables import RunnablePassthrough, RunnableLambda`
- **GOTCHA**: `parse_docs()` must handle both text (Document objects) and images (base64 strings); notebook used `b64decode` check
- **VALIDATE**: `python -c "from app.rag.pipeline import get_chain; print(get_chain())"`

```python
from typing import Dict, Any
from base64 import b64decode
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama
from app.rag.retriever import init_retriever

def parse_docs(docs):
    """Split base64-encoded images and text documents."""
    b64, texts = [], []
    for doc in docs:
        try:
            # If it's bytes that can be decoded as base64 image
            if isinstance(doc, bytes):
                b64decode(doc)
                b64.append(doc)
            elif hasattr(doc, 'text'):
                texts.append(doc)
        except Exception:
            if hasattr(doc, 'text'):
                texts.append(doc)
    return {"images": b64, "texts": texts}

def build_prompt(kwargs):
    docs_by_type = kwargs["context"]
    user_question = kwargs["question"]

    context_text = ""
    if docs_by_type["texts"]:
        for text_element in docs_by_type["texts"]:
            context_text += text_element.text + "\n\n"

    prompt_content = [{"type": "text", "text": f"""
Answer the question based only on the following context, which can include text, tables, and images.
If the context doesn't contain the answer, say "I don't have enough information to answer this question."

Context: {context_text}
Question: {user_question}
"""}]

    if docs_by_type["images"]:
        for image in docs_by_type["images"]:
            prompt_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image}"},
            })

    return ChatPromptTemplate.from_messages([
        HumanMessage(content=prompt_content)
    ])

def get_chain():
    retriever = init_retriever()
    llm = ChatOllama(model="llama3.2:3b", temperature=0)

    chain = (
        {
            "context": retriever | RunnableLambda(parse_docs),
            "question": RunnablePassthrough(),
        }
        | RunnableLambda(build_prompt)
        | llm
        | StrOutputParser()
    )
    return chain

async def query_rag(question: str) -> Dict[str, Any]:
    chain = get_chain()
    response = await chain.ainvoke(question)
    return {"response": response}
```

---

### Phase 3: API Endpoints & Auth

Build FastAPI routes with JWT authentication.

#### Tasks:

**CREATE `backend/app/core/security.py`**

- **IMPLEMENT**: JWT creation, password hashing, auth dependencies
- **PATTERN**: `pwdlib` for password hashing; `PyJWT` for JWT encode/decode
- **IMPORTS**: `import jwt; from pwdlib import PasswordHash; from fastapi import Depends, HTTPException`
- **GOTCHA**: `JWT_SECRET_KEY` min 32 chars; `algorithm="HS256"`; `WWW-Authenticate: Bearer` header for 401
- **VALIDATE**: `python -c "from app.core.security import create_access_token; print(create_access_token({'sub': '1'}))"`

```python
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.core.config import get_settings

settings = get_settings()
password_hash = PasswordHash(schemes=["bcrypt"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return password_hash.verify(plain, hashed)

def decode_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.InvalidTokenError:
        return None

credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)

async def get_current_admin(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception
    return {"user_id": user_id}
```

**CREATE `backend/app/core/deps.py`**

- **IMPLEMENT**: FastAPI dependencies for DB session and current user
- **PATTERN**: `Annotated[Session, Depends(get_db)]` for DB; reuse `get_current_admin`
- **IMPORTS**: `from typing import Annotated; from sqlalchemy.orm import Session`
- **GOTCHA**: Use `functools.partial` if additional params needed; always close DB session
- **VALIDATE**: `python -c "from app.core.deps import get_db; print(get_db)"`

```python
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DbSession = Annotated[Session, Depends(get_db)]

from app.core.security import get_current_admin
CurrentAdmin = Annotated[Dict[str, Any], Depends(get_current_admin)]
```

**CREATE `backend/app/api/auth.py`**

- **IMPLEMENT**: `POST /api/auth/login` with JWT response
- **PATTERN**: `OAuth2PasswordRequestForm` for form data; return `access_token`
- **IMPORTS**: `from fastapi import APIRouter, Depends, HTTPException, status; from fastapi.security import OAuth2PasswordRequestForm`
- **GOTCHA**: For MVP, use single admin from env vars; in production, fetch from DB
- **VALIDATE**: `curl -X POST http://localhost:8000/api/auth/login -d "username=admin&password=..."`

```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.core.config import get_settings
from app.core.security import create_access_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    settings = get_settings()
    # MVP: Single admin from env (in production, fetch from DB)
    admin_username = "admin"  # Or from settings
    admin_password_hash = settings.JWT_SECRET_KEY  # Placeholder: store hashed password in env

    if form_data.username != admin_username or not verify_password(form_data.password, admin_password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": admin_username})
    return {"access_token": access_token, "token_type": "bearer"}
```

**CREATE `backend/app/api/documents.py`**

- **IMPLEMENT**: Document upload, list, delete endpoints (admin only)
- **PATTERN**: `File(...)` for upload; `BackgroundTasks` for async ingestion
- **IMPORTS**: `from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks`
- **GOTCHA**: `BackgroundTasks` for long-running ingestion; update document status after completion
- **VALIDATE**: `curl -X POST -H "Authorization: Bearer ..." -F "file=@test.pdf" http://localhost:8000/api/documents/upload`

```python
import asyncio
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session
from app.core.deps import DbSession, CurrentAdmin
from app.db.models.document import Document
from app.rag.ingestion import ingest_document
from app.rag.summarizer import summarize_texts, summarize_tables, summarize_images
from app.rag.retriever import init_retriever, add_documents_to_retriever
import uuid

router = APIRouter(prefix="/api/documents", tags=["documents"])

async def process_document(doc_id: str, file_path: str, filename: str, db: Session):
    """Background task to ingest and index document."""
    try:
        # Update status
        doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
        if doc:
            doc.status = "processing"
            db.commit()

        # Ingest
        result = ingest_document(file_path)
        texts, tables, images = result["texts"], result["tables"], result["images"]

        # Summarize
        text_summaries = await summarize_texts([t.text for t in texts])
        table_summaries = await summarize_tables(tables) if tables else []
        image_summaries = await summarize_images(images) if images else []

        # Add to retriever
        retriever = init_retriever()
        await add_documents_to_retriever(
            retriever, texts, text_summaries, tables, table_summaries, images, image_summaries
        )

        # Update status
        if doc:
            doc.status = "ready"
            doc.chunk_count = str(len(texts) + len(tables) + len(images))
            db.commit()
    except Exception as e:
        if doc:
            doc.status = "failed"
            db.commit()
        raise

@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    db: DbSession,
    _: CurrentAdmin,
    file: UploadFile = File(...),
):
    # Save file
    import os
    upload_dir = "data/raw"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = f"{upload_dir}/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Create document record
    doc = Document(
        filename=file.filename,
        file_path=file_path,
        status="uploaded",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Process in background
    background_tasks.add_task(process_document, str(doc.id), file_path, file.filename, db)

    return {"id": str(doc.id), "filename": doc.filename, "status": "processing"}

@router.get("/")
async def list_documents(db: DbSession, _: CurrentAdmin, status: str = Query(None)):
    query = db.query(Document)
    if status:
        query = query.filter(Document.status == status)
    return [{"id": str(d.id), "filename": d.filename, "status": d.status} for d in query.all()]

@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: DbSession, _: CurrentAdmin):
    doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}
```

**CREATE `backend/app/api/chat.py`**

- **IMPLEMENT**: `POST /api/chat` (public) + `POST /api/admin/chat` (with sources)
- **PATTERN**: Return response + optional sources; `session_id` for conversation tracking
- **IMPORTS**: `from fastapi import APIRouter, Depends, Body; from pydantic import BaseModel`
- **GOTCHA**: Admin chat returns sources (retrieved docs); public chat returns response only
- **VALIDATE**: `curl -X POST -H "Content-Type: application/json" -d '{"query": "test"}' http://localhost:8000/api/chat`

```python
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Body
from pydantic import BaseModel
from app.rag.pipeline import query_rag

router = APIRouter(tags=["chat"])

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None

@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    result = await query_rag(request.query)
    return {"response": result["response"], "session_id": request.session_id}

# Admin chat with sources (requires auth)
from app.core.deps import CurrentAdmin

@router.post("/api/admin/chat", response_model=ChatResponse)
async def admin_chat(request: ChatRequest, _: CurrentAdmin):
    # Similar to chat but also return retrieved sources
    result = await query_rag(request.query)
    return {
        "response": result["response"],
        "session_id": request.session_id,
        "sources": result.get("sources", [])
    }
```

**CREATE `backend/app/api/admin.py`**

- **IMPLEMENT**: `GET /api/admin/stats` for dashboard
- **PATTERN**: Aggregate counts from Qdrant + PostgreSQL
- **IMPORTS**: `from fastapi import APIRouter, Depends; from app.core.deps import CurrentAdmin`
- **GOTCHA**: Qdrant collection count via `vectorstore.client.get_collection_info()`
- **VALIDATE**: `curl -H "Authorization: Bearer ..." http://localhost:8000/api/admin/stats`

```python
from fastapi import APIRouter, Depends
from app.core.deps import CurrentAdmin, DbSession
from app.db.models.document import Document

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/stats")
async def get_stats(db: DbSession, _: CurrentAdmin):
    total = db.query(Document).count()
    ready = db.query(Document).filter(Document.status == "ready").count()
    failed = db.query(Document).filter(Document.status == "failed").count()
    processing = db.query(Document).filter(Document.status == "processing").count()

    # Qdrant count (simplified)
    from app.rag.retriever import init_retriever
    retriever = init_retriever()
    chunk_count = retriever.vectorstore.client.get_collection_info("multi_modal_rag").points_count

    return {
        "total_documents": total,
        "ready_documents": ready,
        "failed_documents": failed,
        "processing_documents": processing,
        "total_chunks": chunk_count,
    }
```

---

### Phase 4: Main App & Integration

Wire everything together in FastAPI `main.py`.

#### Tasks:

**CREATE `backend/app/main.py`**

- **IMPLEMENT**: FastAPI app with CORS, exception handlers, router registration
- **PATTERN**: `app.add_middleware(CORSMiddleware, ...)` with explicit origins
- **IMPORTS**: `from fastapi import FastAPI; from fastapi.middleware.cors import CORSMiddleware`
- **GOTCHA**: Never use wildcard `*` with `allow_credentials=True`; create tables on startup
- **VALIDATE**: `uvicorn app.main:app --reload` then visit `http://localhost:8000/docs`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.db.models import create_tables
from app.api import auth, documents, chat, admin

settings = get_settings()

app = FastAPI(
    title="Quaestio RAG API",
    description="Enterprise Multimodal RAG System",
    version="0.1.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

# Create tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

# Include routers
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(admin.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task 1: CREATE `docker-compose.yml`

- **IMPLEMENT**: Multi-service Docker Compose with Ollama, Qdrant, PostgreSQL, Backend
- **PATTERN**: Research findings Qdrant v1.14.0 pinned, healthcheck for Qdrant
- **IMPORTS**: N/A
- **GOTCHA**: Qdrant API key optional for MVP; PostgreSQL password must be URL-encoded if special chars
- **VALIDATE**: `docker compose -f docker-compose.yml config`

### Task 2: CREATE `backend/Dockerfile`

- **IMPLEMENT**: Python 3.14 slim with system deps for unstructured
- **PATTERN**: `apt-get install poppler-utils tesseract-ocr libmagic-dev`
- **IMPORTS**: N/A
- **GOTCHA**: `--no-cache-dir` for smaller image; `uvicorn --reload` only for dev
- **VALIDATE**: `docker build -t quaestio_backend ./backend`

### Task 3: CREATE `backend/pyproject.toml`

- **IMPLEMENT**: All Phase 1 dependencies managed by `uv` (replaces `requirements.txt`)
- **PATTERN**: PEP 621 compliant `[project.dependencies]`; use `uv add <pkg>` to add deps
- **IMPORTS**: N/A
- **GOTCHA**: `langchain-qdrant` not `langchain-community`; `langchain-postgres` for PostgresByteStore; `uv` auto-resolves conflicts
- **VALIDATE**: `uv sync --fresh` (creates `.venv` + installs deps); `uv run python -c "import fastapi; print('OK')"`

```toml
[project]
name = "quaestio-backend"
version = "0.1.0"
description = "Quaestio RAG Backend - Enterprise Multimodal RAG System"
requires-python = ">=3.14"
dependencies = [
    # FastAPI
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.34.0",
    "python-multipart>=0.0.9",

    # Environment & Config
    "pydantic-settings>=2.0.0",

    # Auth
    "PyJWT>=2.8.0",
    "passlib[bcrypt]>=0.4.0",

    # LangChain
    "langchain>=0.3.0",
    "langchain-core>=0.3.0",
    "langchain-community>=0.3.0",
    "langchain-ollama>=0.2.0",

    # Vector Store
    "langchain-qdrant>=0.1.0",
    "qdrant-client>=1.10.0",

    # Database
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.0",
    "langchain-postgres>=0.1.0",

    # Document Processing
    "unstructured[all-docs]>=0.11.0",
    "langchain-unstructured>=0.1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.uv]
dev-dependencies = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "httpx>=0.27.0",  # For FastAPI test client
]
```

**Note**: `requirements.txt` is removed. Use `uv` commands:
- `uv sync` — install all dependencies (creates `.venv` automatically)
- `uv add <package>` — add new dependency
- `uv run <command>` — run in project environment
- `uvicorn app.main:app --reload` — start dev server (use `uv run` prefix)

Design unit tests following existing patterns (none yet, use standard pytest):

```python
# backend/tests/test_ingestion.py
from app.rag.ingestion import ingest_document

def test_ingest_pdf():
    result = ingest_document("backend/data/raw/Rencana Strategis Formadiksi UM Tahun 2020.pdf")
    assert "texts" in result
    assert len(result["texts"]) > 0
```

### Integration Tests

Scope: Full API workflow (upload → ingest → query)

```bash
# Run integration tests with live services
pytest backend/tests/integration/ -v --integration
```

### Edge Cases

- ❌ Invalid file type upload → 400 error
- ❌ Ollama offline → 503 error with clear message
- ❌ Qdrant unreachable → 503 error
- ❌ Invalid JWT → 401 with `WWW-Authenticate: Bearer`
- ❌ Document ingestion failure → status="failed" with error message
- ✓ Large file upload (>50MB) → rejected with clear error
- ✓ Multimodal query (text + image) → correct response with image context

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
# Python syntax check
python -m py_compile backend/app/main.py
python -m py_compile backend/app/rag/*.py
python -m py_compile backend/app/api/*.py
python -m py_compile backend/app/core/*.py
python -m py_compile backend/app/db/**/*.py

# Docker Compose validation
docker compose -f docker-compose.yml config
```

### Level 2: Unit Tests

```bash
# Run all unit tests
cd backend && pytest tests/ -v --tb=short

# Run specific test file
pytest backend/tests/test_ingestion.py -v
```

### Level 3: Integration Tests

```bash
# Start all services
docker compose up -d

# Wait for services to be ready
sleep 30

# Test health endpoint
curl http://localhost:8000/health

# Test auth
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login -d "username=admin&password=..." | jq -r '.access_token')

# Test document upload
curl -X POST -H "Authorization: Bearer $TOKEN" -F "file=@backend/data/raw/Rencana Strategis Formadiksi UM Tahun 2020.pdf" http://localhost:8000/api/documents/upload

# Test chat
curl -X POST -H "Content-Type: application/json" -d '{"query": "Apa tujuan website Formadiksi?"}' http://localhost:8000/api/chat

# Test admin stats
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/admin/stats
```

### Level 4: Manual Validation

1. Visit `http://localhost:8000/docs` (Swagger UI)
2. Login via `/api/auth/login` → copy token
3. Upload a PDF via `/api/documents/upload` (authorization header)
4. Wait for status → "ready" (poll `/api/documents?status=ready`)
5. Query via `/api/chat` → receive grounded answer
6. Query via `/api/admin/chat` → receive answer + sources
7. Verify Qdrant data: `curl http://localhost:6333/collections/multi_modal_rag` (Qdrant dashboard: `http://localhost:6333/dashboard`)

### Level 5: Additional Validation (Docker)

```bash
# Verify all containers running
docker ps | grep quaestio

# Check Ollama has required models
docker exec quaestio_ollama ollama list | grep -E "llama3.2|llava|qwen3"

# Check PostgreSQL tables created
docker exec quaestio_postgres psql -U quaestio -d quaestio -c "\dt"

# Check Qdrant collection
curl http://localhost:6333/collections/multi_modal_rag
```

---

## ACCEPTANCE CRITERIA

- [ ] Admin can login via `POST /api/auth/login` and receive JWT
- [ ] Admin can upload PDF/DOCX/MD/TXT via `POST /api/documents/upload`
- [ ] Document status transitions: `uploaded` → `processing` → `ready` (or `failed`)
- [ ] Admin can list documents with `GET /api/documents`
- [ ] Admin can delete document with `DELETE /api/documents/{id}`
- [ ] Public user can query via `POST /api/chat` without auth
- [ ] Admin can query via `POST /api/admin/chat` with source attribution
- [ ] RAG pipeline uses Qdrant (not ChromaDB) for vector storage
- [ ] RAG pipeline uses PostgreSQL PostgresByteStore (not InMemoryStore)
- [ ] All data persists after `docker compose down && docker compose up`
- [ ] Responses are grounded in document content (not hallucinated)
- [ ] Multimodal queries work (text + images from documents)
- [ ] CORS allows frontend at `http://localhost:3000`
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage meets requirements (80%+)

---

## COMPLETION CHECKLIST

- [ ] All 22 step-by-step tasks completed in order
- [ ] Each task validation passed immediately after implementation
- [ ] All Level 1-5 validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or syntax errors
- [ ] Manual testing confirms all user stories work
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability
- [ ] `docker-compose.yml` brings up full stack without errors
- [ ] Data persists across container restarts

---

## NOTES

### Design Decisions

1. **Qdrant over ChromaDB**: Research shows Qdrant is production-grade (Rust-based, 3ms p50 latency), while ChromaDB is prototyping-only (no replication, single-node). Qdrant's `langchain-qdrant` integration is mature in 2026.

2. **PostgresByteStore over InMemoryStore**: `InMemoryStore` loses all data on restart. `PostgresByteStore` (from `langchain-postgres`) persists key-value pairs in PostgreSQL, sharing the same DB instance used for `users` and `documents` tables.

3. **llava:7b over GPT-4o-mini**: User requirement is "local only (Ollama)". Notebook used `gpt-4o-mini` for image summarization; replaced with `llava:7b` which runs locally via Ollama.

4. **Single PostgreSQL container**: Both relational data (users, documents) and docstore (key-value) share the same PostgreSQL instance. No need for 2 containers.

5. **BackgroundTasks for ingestion**: Document ingestion (partition → summarize → index) can take 30-60 seconds for large PDFs. Using FastAPI `BackgroundTasks` to avoid blocking the upload request.

### Key Migration Points from Notebook

| Notebook Code | Production Code | Reason |
|---------------|----------------|--------|
| `Chroma(embedding_function=...)` | `QdrantVectorStore(embedding=..., url=...)` | Production-grade vector store |
| `InMemoryStore()` | `PostgresByteStore(connection_string=...)` | Persistent across restarts |
| `OllamaEmbeddings(model="qwen3-embedding:0.6b")` | Same (unchanged) | Meets local-only requirement |
| `ChatOllama(model="llama3.2:3b")` for RAG | Same (unchanged) | Meets local-only requirement |
| `ChatOpenAI(model="gpt-4o-mini")` for images | `ChatOllama(model="llava:7b")` | Local-only replacement |
| Notebook cells executed manually | FastAPI endpoints + BackgroundTasks | API accessibility |

### Gotchas & Anti-Patterns

- ⚠️ **Qdrant client**: Use `url="http://qdrant:6333"` in Docker, `localhost:6333` for local dev
- ⚠️ **PostgresByteStore**: Uses `connection_string=` not `url=`; param name is `byte_store` in `MultiVectorRetriever`
- ⚠️ **Ollama models**: Must be pre-pulled in Docker entrypoint; `llava:7b` is ~4.7GB download
- ⚠️ **unstructured**: Requires system deps (poppler-utils, tesseract-ocr) in Dockerfile
- ⚠️ **JWT secret**: Must be 32+ chars; generate with `openssl rand -hex 32`
- ⚠️ **CORS**: No wildcards with `allow_credentials=True`; explicitly list origins

---

*Plan Version:* 1.0  
*Created:* 2026-05-05  
*Author:* AI Assistant (based on PRD.md + codebase analysis + research)  
*Next Review:* After Phase 1 implementation complete
