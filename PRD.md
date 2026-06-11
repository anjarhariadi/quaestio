# Product Requirements Document (PRD)

## Quaestio — Enterprise Multimodal RAG System

---

## 1. Executive Summary

Quaestio is an enterprise-grade, local-first Retrieval-Augmented Generation (RAG) system designed for company internal knowledge management. The system enables company administrators to upload, manage, and organize multimodal documents (PDF, DOCX, MD, TXT) into a searchable knowledge base, while allowing employees and stakeholders to query that knowledge through a natural language chat interface.

The core value proposition is **complete data privacy and control** — all LLM inference, embeddings, and vector storage run locally via Ollama, ensuring no proprietary company data leaves the organization's infrastructure. The system uses a multimodal RAG pipeline (tested and validated in `langchain_multimodal.ipynb`) that processes text, tables, and images from documents, generating summaries for efficient retrieval while preserving original content for accurate responses.

The MVP goal is to deliver a functional admin dashboard for document management and a working chat interface for end users, powered by a robust local RAG pipeline using Qdrant (vector store), PostgreSQL (relational data + docstore), and Ollama (local LLMs and embeddings).

---

## 2. Mission

**Mission Statement:**  
To empower organizations with a private, intelligent, and scalable knowledge management system that transforms static company documents into an interactive, queryable knowledge base — all while maintaining complete data sovereignty.

**Core Principles:**

1. **Privacy First** — All data processing, embeddings, and inference happen locally; no external API calls for core functionality
2. **Multimodal Intelligence** — Support for text, tables, and images within documents, preserving rich document structure
3. **Production-Grade Reliability** — Use battle-tested components (Qdrant, PostgreSQL) over prototyping tools (ChromaDB InMemoryStore)
4. **Simple, Focused UI** — Admin dashboard for management, clean chat interface for end users, no feature bloat

---

## 3. Target Users

### Primary Personas

**Persona 1: Admin User (Company Knowledge Manager)**

- **Role:** IT administrator or knowledge manager responsible for maintaining company documentation
- **Technical Comfort:** Moderate — comfortable with file uploads, basic web interfaces
- **Key Needs:**
  - Upload company documents (PDF proposals, DOCX reports, policy documents)
  - Monitor ingestion status and system health
  - Delete or reprocess outdated documents
  - Preview chat responses with source attribution
- **Pain Points:**
  - Currently managing documents in scattered file systems
  - No easy way to make document content searchable via natural language -担心 data privacy when using cloud-based AI tools

**Persona 2: End User (Employee / Stakeholder)**

- **Role:** Employee or external stakeholder needing quick answers from company knowledge base
- **Technical Comfort:** Low to moderate — expects a simple chat interface like ChatGPT
- **Key Needs:**
  - Ask questions in natural language about company policies, reports, strategies
  - Receive accurate, cited answers grounded in actual documents
  - Quick response times (sub-5-second)
- **Pain Points:**
  - Digging through long PDFs and DOCX files to find specific information
  - Uncertainty about whether information is current or outdated
  - No centralized, searchable knowledge base

---

## 4. MVP Scope

### In Scope ✅

**Core Functionality**

- ✅ Admin authentication (JWT-based, single admin user)
- ✅ Document upload (PDF, DOCX, MD, TXT)
- ✅ Multimodal document ingestion (text, tables with HTML, images as base64)
- ✅ Document summarization (text/tables via `llama3.2:3b`, images via `llava:7b`)
- ✅ Vector embeddings (`qwen3-embedding:0.6b` via Ollama)
- ✅ Vector storage with Qdrant (persistent, production-grade)
- ✅ Document store with PostgreSQL (`PostgresByteStore` for `MultiVectorRetriever`)
- ✅ RAG pipeline: retrieve → build context → generate response
- ✅ Public chat interface (no auth required)
- ✅ Admin chat preview with source attribution
- ✅ Document management (list, delete, reprocess)
- ✅ Basic admin dashboard (stats: doc count, chunk count)

**Technical**

- ✅ FastAPI backend with modular RAG pipeline
- ✅ Vite + React frontend-admin
- ✅ Qdrant as vector database (Docker container)
- ✅ PostgreSQL as relational DB + docstore backend (single container)
- ✅ Ollama for local LLM inference (Docker container)
- ✅ Docker Compose for multi-service orchestration

**Deployment**

- ✅ Local-first deployment via Docker Compose
- ✅ Environment-based configuration (`.env` file)

### Out of Scope ❌

**Core Functionality**

- ❌ Multi-user roles (beyond single admin)
- ❌ Embeddable chat widget for external websites
- ❌ Document versioning and diff viewing
- ❌ Advanced analytics (query volume, popular questions, etc.)
- ❌ Unanswered question alerts / email notifications
- ❌ Multi-tenant / multi-department isolation
- ❌ Cloud deployment options (Pinecone, OpenAI, etc.)

**Technical**

- ❌ Redis caching layer
- ❌ Hybrid search (BM25 + vector) — vector-only for MVP
- ❌ Reranking with cross-encoder
- ❌ Streaming responses (token-by-token)
- ❌ Knowledge graph integration (Neo4j)
- ❌ Horizontal scaling / sharding

**Integration**

- ❌ SharePoint / Google Drive connectors
- ❌ Slack / Teams bot integration
- ❌ Webhook-based document sync
- ❌ REST API for third-party integrations

---

## 5. User Stories

**Story 1: Admin Document Upload**

> As an **admin**, I want to upload a PDF proposal document, so that employees can ask questions about its content through the chat interface.
>
> **Example:** Admin logs in, navigates to Documents page, drags `Q3_Strategy_Report.pdf` into the upload zone. The system shows "Processing..." then "Ready" status. Employee later asks "What are the Q3 strategic goals?" and receives a grounded answer.

**Story 2: Admin Document Management**

> As an **admin**, I want to view all uploaded documents with their processing status, so that I can identify and fix failed ingestions.
>
> **Example:** Admin sees a table showing 12 documents — 10 with green "Ready" badges, 2 with red "Failed" badges. Admin clicks "Reprocess" on a failed document, and it re-enters the ingestion pipeline.

**Story 3: Admin Chat Preview with Sources**

> As an **admin**, I want to test the chat interface and see which document chunks were retrieved, so that I can verify answer quality and traceability.
>
> **Example:** Admin types "What is the budget for 2026?" in the admin chat. The system returns "$2.4M allocated for R&D" and shows 3 retrieved source chunks with document names and relevance scores.

**Story 4: End User Natural Language Query**

> As an **end user**, I want to ask questions about company documents in natural language, so that I can get quick answers without reading entire PDFs.
>
> **Example:** Employee asks "Berapa anggaran untuk divisi PSDM?" (How much is the budget for HR development division?). The system responds with the exact figure and cites the source document.

**Story 5: End User Multimodal Query**

> As an **end user**, I want to ask questions about content in document images or tables, so that I get complete answers beyond just text.
>
> **Example:** Employee asks "Jelaskan arsitektur transformer!" (Explain the transformer architecture!). The system uses `llava:7b` image summaries to answer, referencing the transformer diagram image from the uploaded PDF.

**Story 6: Admin Dashboard Overview**

> As an **admin**, I want to see system statistics at a glance, so that I can monitor system health and usage.
>
> **Example:** Admin visits the Dashboard and sees: "15 Documents", "342 Vector Chunks", "127 Queries This Week", with a quick-action "Upload New Document" button.

**Story 7: Admin Document Deletion**

> As an **admin**, I want to delete a document and all its associated vectors/chunks, so that outdated information doesn't appear in search results.
>
> **Example:** Admin clicks the delete icon next to `2023_Old_Policy.pdf`, confirms the action, and the system removes the document record, vector embeddings, and docstore entries.

**Technical Story: RAG Pipeline Rebuild**

> As a **developer**, I want the RAG pipeline to use persistent Qdrant + PostgreSQL instead of ChromaDB + InMemoryStore, so that the system survives restarts and can scale to production workloads.
>
> **Example:** After a server restart, the system retains all 15 documents and 342 chunks — Qdrant and PostgreSQL persist data across container restarts.

---

## 6. Core Architecture & Patterns

### High-Level Architecture

```
┌─────────────────────────────────────────────────────┐
│         Frontend-Admin (Vite + React)               │
│  Login │ Dashboard │ Documents │ Chat Preview       │
└──────────────────────┬──────────────────────────────┘
                       │ REST API + JWT
┌──────────────────────┴───────────────────────────────┐
│            Backend (FastAPI)                         │
│  ┌────────────────────────────────────────────────┐  │
│  │              RAG Pipeline                      │  │
│  │  Ingestion → Summarise → Embed → Retrieve      │  │
│  │  (Unstructured)  (Ollama)  (Ollama)  (Qdrant)  │  │
│  └────────────────────────────────────────────────┘  │
│  Auth (JWT) │ Documents API │ Chat API               │
└───────────┬──────────────┬───────────────────────────┘
            │              │
    ┌───────┴─────┐  ┌─────┴────────┐
    │  Qdrant     │  │  PostgreSQL  │
    │  (vector    │  │  (users,     │
    │   store)    │  │   docs,      │
    │             │  │   docstore)  │
    └─────────────┘  └──────────────┘
    ┌─────────────┐
    │  Ollama     │
    │  (llama3.2  │
    │   llava)    │
    └─────────────┘
```

### Key Design Patterns

| Pattern                           | Implementation                        | Purpose                                                            |
| --------------------------------- | ------------------------------------- | ------------------------------------------------------------------ |
| **Multi-Vector Retrieval**        | `MultiVectorRetriever` (LangChain)    | Summaries indexed in Qdrant, originals retrieved from docstore     |
| **Two-Phase Document Processing** | Ingestion → Summarization             | Efficient retrieval via summaries, accurate answers from originals |
| **Repository Pattern**            | `ChromaDBStore` → `QdrantVectorStore` | Swap vector stores without changing business logic                 |
| **Dependency Injection**          | FastAPI `Depends()`                   | Inject JWT auth, DB sessions, RAG pipeline                         |
| **Environment-Based Config**      | Pydantic Settings                     | Separate dev/staging/prod configs via `.env`                       |

### Directory Structure

```
quaestio/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entry, CORS, middleware
│   │   ├── api/
│   │   │   ├── auth.py           # POST /login, JWT issue
│   │   │   ├── documents.py     # CRUD + upload/delete/reprocess
│   │   │   ├── chat.py          # POST /chat (public), POST /admin/chat
│   │   │   └── admin.py        # GET /stats
│   │   ├── core/
│   │   │   ├── config.py       # Pydantic Settings (env vars)
│   │   │   ├── security.py     # JWT creation, password hash
│   │   │   └── deps.py         # FastAPI dependencies
│   │   └── rag/
│   │       ├── ingestion.py    # partition_pdf/docx via Unstructured
│   │       ├── summarizer.py   # Text/tables: llama3.2, Images: llava
│   │       ├── retriever.py     # Qdrant + PostgresByteStore (UPDATED)
│   │       ├── pipeline.py     # Full RAG chain (port from notebook)
│   │       └── models.py       # Ollama LLM & Embedding init
│   ├── db/
│   │   ├── session.py       # SQLAlchemy engine + session
│   │   └── models/
│   │       ├── document.py    # Document(id, filename, status, metadata)
│   │       └── user.py        # Admin user (id, username, hash)
│   ├── data/
│   │   ├── raw/              # Uploaded files stored here
│   │   └── processed/       # Optional markdown exports
│   └── requirements.txt
├── frontend-admin/               # Vite + React + TypeScript
│   ├── src/
│   │   ├── features/              # Feature-based modules
│   │   │   ├── auth/
│   │   │   │   ├── schema/      # Zod schemas + types (DTOs)
│   │   │   │   ├── components/  # LoginForm (shadcn + react-hook-form)
│   │   │   │   └── api/         # POST /api/auth/login
│   │   │   ├── dashboard/
│   │   │   │   ├── schema/      # Stats response types
│   │   │   │   ├── components/  # StatsCard, StatsGrid
│   │   │   │   └── api/         # GET /api/admin/stats
│   │   │   ├── documents/
│   │   │   │   ├── schema/      # Document types + upload schema
│   │   │   │   ├── components/  # UploadZone, DocumentTable, DocumentActions
│   │   │   │   └── api/         # CRUD document endpoints
│   │   │   └── chat/
│   │   │       ├── schema/      # Chat request/response types
│   │   │       ├── components/  # ChatForm, MessageList, SourcePanel
│   │   │       └── api/         # POST /api/chat, /api/admin/chat
│   │   ├── pages/                # Route-level page orchestration
│   │   │   ├── LoginPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── DocumentsPage.tsx
│   │   │   └── ChatPage.tsx
│   │   ├── lib/
│   │   │   └── api-client.ts     # Axios instance + JWT interceptor
│   │   ├── components/           # Shared app components
│   │   │   ├── ui/              # shadcn/ui primitives
│   │   │   ├── Layout.tsx       # App shell (sidebar/header)
│   │   │   └── ProtectedRoute.tsx
│   │   ├── hooks/
│   │   │   └── useAuth.ts
│   │   ├── context/
│   │   │   └── AuthContext.tsx
│   │   ├── router.tsx            # Central route definitions
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── components.json           # shadcn/ui configuration
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   └── postcss.config.js
├── docker-compose.yml           # Ollama + Qdrant + Postgres + Backend + Frontend
├── .env
└── PRD.md
```

---

## 7. Tools/Features

### Feature: Admin Authentication

| Property         | Value                                                               |
| ---------------- | ------------------------------------------------------------------- |
| **Purpose**      | Secure admin-only access to document management and chat preview    |
| **Method**       | JWT (JSON Web Token) via `python-jose` or `PyJWT`                   |
| **Storage**      | Single admin user in PostgreSQL `users` table (or env vars for MVP) |
| **Token Expiry** | 24 hours                                                            |
| **Endpoints**    | `POST /api/auth/login`                                              |

### Feature: Document Upload & Ingestion

| Property              | Value                                                               |
| --------------------- | ------------------------------------------------------------------- |
| **Supported Formats** | PDF, DOCX, TXT, MD                                                  |
| **Ingestion Engine**  | `unstructured` library (`partition_pdf`, `partition_docx`)          |
| **Extraction**        | Text (with heading detection), Tables (as HTML), Images (as base64) |
| **Chunking Strategy** | `by_title` for PDF, paragraph-based for DOCX                        |
| **Max File Size**     | 50MB (configurable)                                                 |
| **Endpoints**         | `POST /api/documents/upload`, `POST /api/documents/reprocess/{id}`  |

### Feature: Multimodal Summarization

| Content Type    | Model                  | Purpose                                        |
| --------------- | ---------------------- | ---------------------------------------------- |
| Text chunks     | `llama3.2:3b` (Ollama) | Generate concise summaries for vector indexing |
| Tables (HTML)   | `llama3.2:3b` (Ollama) | Summarize table structure and key data         |
| Images (base64) | `llava:7b` (Ollama)    | Describe image content for retrieval           |

### Feature: Vector Search & Retrieval

| Property              | Value                                                               |
| --------------------- | ------------------------------------------------------------------- |
| **Vector Store**      | Qdrant (`langchain_qdrant.QdrantVectorStore`)                       |
| **Docstore**          | PostgreSQL (`langchain_postgres.PostgresByteStore`)                 |
| **Embedding Model**   | `qwen3-embedding:0.6b` via Ollama                                   |
| **Retrieval Pattern** | `MultiVectorRetriever` — summaries in Qdrant, originals in docstore |
| **Top-K**             | 5 (configurable)                                                    |
| **Distance Metric**   | Cosine similarity (Qdrant default)                                  |

### Feature: RAG Pipeline

```
User Query
    ↓
Query Embedding (qwen3-embedding:0.6b)
    ↓
Retrieve top-5 summaries from Qdrant
    ↓
Fetch original documents from PostgresByteStore (via doc_id)
    ↓
Parse docs: separate text blocks from base64 images
    ↓
Build prompt with context + images (if any)
    ↓
Generate response via llama3.2:3b (text) or llava:7b (multimodal)
    ↓
Return response + source attribution
```

### Feature: Chat Interface

| Property             | Value                                                          |
| -------------------- | -------------------------------------------------------------- |
| **Public Endpoint**  | `POST /api/chat` — no auth required                            |
| **Admin Endpoint**   | `POST /api/admin/chat` — returns retrieved sources             |
| **Request Format**   | `{ "query": "...", "session_id": "..." }`                      |
| **Response Format**  | `{ "response": "...", "session_id": "...", "sources": [...] }` |
| **Session Tracking** | `session_id` (UUID, optional) for conversation continuity      |

### Feature: Admin Dashboard

| Widget               | Data Source                       | Purpose                   |
| -------------------- | --------------------------------- | ------------------------- |
| Total Documents      | `documents` table COUNT           | Quick health check        |
| Ready / Failed Count | `documents` table GROUP BY status | Identify ingestion issues |
| Total Chunks         | Qdrant collection count           | Vector store size         |
| Recent Queries       | `conversations` table (optional)  | Usage tracking            |
| Quick Upload         | Direct link to Documents page     | Fast action               |

---

## 8. Technology Stack

### Backend

| Component            | Technology                                 | Version | Purpose                                  |
| -------------------- | ------------------------------------------ | ------- | ---------------------------------------- |
| **Framework**        | FastAPI                                    | ^0.115  | REST API server                          |
| **ASGI Server**      | Uvicorn                                    | ^0.34   | Production server                        |
| **RAG Framework**    | LangChain (langchain, langchain-community) | ^0.3    | RAG pipeline orchestration               |
| **Vector Store**     | Qdrant (via `langchain_qdrant`)            | ^1.7    | Vector database                          |
| **Relational DB**    | PostgreSQL                                 | 16      | Users, documents metadata, docstore      |
| **Docstore**         | `langchain_postgres.PostgresByteStore`     | ^0.1    | Key-value store for MultiVectorRetriever |
| **Embeddings**       | `langchain_ollama.OllamaEmbeddings`        | ^0.2    | qwen3-embedding:0.6b                     |
| **LLM**              | `langchain_ollama.ChatOllama`              | ^0.2    | llama3.2:3b, llava:7b                    |
| **Document Parsing** | `unstructured`                             | ^0.11   | PDF/DOCX ingestion                       |
| **Image Processing** | Pillow, poppler-utils, Tesseract           | —       | Image extraction/OCR                     |
| **Auth**             | `python-jose` or `PyJWT`                   | ^3.4    | JWT token handling                       |
| **Password Hashing** | `bcrypt`                                   | ^4.2    | Secure password storage                  |
| **DB ORM**           | SQLAlchemy                                 | ^2.0    | PostgreSQL ORM                           |
| **Env Config**       | Pydantic Settings                          | ^2.0    | Environment-based configuration          |

### Frontend (Admin)

| Component              | Technology                     | Version | Purpose                                    |
| ---------------------- | ------------------------------ | ------- | ------------------------------------------ |
| **Framework**          | React                          | ^18     | UI library                                 |
| **Build Tool**         | Vite                           | ^5      | Fast dev server and build                  |
| **Language**           | TypeScript                     | ^5      | Type safety                                |
| **Routing**            | React Router                   | ^6      | Page navigation                            |
| **HTTP Client**        | Axios                          | ^1.6    | API requests with JWT interceptor          |
| **Form Handling**      | react-hook-form + zod          | ^7 / ^3 | Performant forms with schema validation    |
| **Styling**            | Tailwind CSS                   | ^3.4    | Utility-first CSS                          |
| **UI Components**      | shadcn/ui                      | ^0.8    | Pre-built accessible components (Field, Input, etc.) |
| **State/Data**         | React Query (TanStack)         | ^5      | Server state fetching and caching          |

### Infrastructure (Docker)

| Service        | Image                                  | Purpose                              |
| -------------- | -------------------------------------- | ------------------------------------ |
| **Ollama**     | `ollama/ollama:latest`                 | Local LLM and embedding server       |
| **Qdrant**     | `qdrant/qdrant:latest`                 | Vector database (port 6333)          |
| **PostgreSQL** | `postgres:16`                          | Relational DB + docstore (port 5432) |
| **Backend**    | Built from `backend/Dockerfile`        | FastAPI app (port 8000)              |
| **Frontend**   | Built from `frontend-admin/Dockerfile` | Vite React app (port 3000)           |

### Optional / Future Dependencies

| Dependency | Purpose                                     | Phase  |
| ---------- | ------------------------------------------- | ------ |
| Redis      | Caching layer for frequent queries          | Future |
| Weaviate   | Alternative vector DB with hybrid search    | Future |
| pgvector   | Alternative vector search within PostgreSQL | Future |
| Streamlit  | Alternative simple UI for admin             | Future |
| Next.js    | Alternative frontend framework              | Future |

---

## 9. Security & Configuration

### Authentication & Authorization

| Property                | Value                                                                             |
| ----------------------- | --------------------------------------------------------------------------------- |
| **Auth Method**         | JWT (HS256 algorithm)                                                             |
| **Token Storage**       | `localStorage` (frontend)                                                         |
| **Admin Auth Only**     | MVP has single admin user; endpoints protected via `get_current_admin` dependency |
| **Public Endpoints**    | `POST /api/chat` — no auth required                                               |
| **Protected Endpoints** | All `/api/documents/*` and `/api/admin/*` routes                                  |
| **Password Storage**    | Bcrypt-hashed, stored in PostgreSQL or env var                                    |

### Configuration Management

```bash
# .env (backend)
SECRET_KEY=your-super-secret-jwt-key-change-in-prod
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=bcrypt-hashed-password

# Ollama
OLLAMA_BASE_URL=http://ollama:11434

# Qdrant
QDRANT_URL=http://qdrant:6333

# PostgreSQL
POSTGRES_URL=postgresql://quaestio:password@postgres:5432/quaestio
POSTGRES_USER=quaestio
POSTGRES_PASSWORD=secure-password-here

# App
DEBUG=False
MAX_FILE_SIZE_MB=50
```

### Security Scope

**In Scope:**

- ✅ JWT-based admin authentication
- ✅ Password hashing with bcrypt
- ✅ CORS configuration (restrict to known origins)
- ✅ File upload validation (extension, size, magic bytes)
- ✅ SQL injection protection (SQLAlchemy ORM)
- ✅ Local-only data processing (no external API calls)

**Out of Scope:**

- ❌ Multi-user role management
- ❌ Rate limiting (can be added via middleware later)
- ❌ HTTPS/TLS termination (assumed to be handled by reverse proxy in prod)
- ❌ audit logging
- ❌ Document-level access control (all documents are global for MVP)

### Deployment Considerations

- Docker Compose orchestrates all services locally
- Each service has named volumes for data persistence
- Environment variables injected via `.env` file and `docker-compose.yml`
- Qdrant data persists in `qdrant_data` volume
- PostgreSQL data persists in `pg_data` volume
- Ollama models persist in `ollama_data` volume
- No external network exposure required for core functionality

---

## 10. API Specification

### Authentication

#### `POST /api/auth/login`

Authenticate admin user and receive JWT token.

**Request:**

```json
{
  "username": "admin",
  "password": "secure-password"
}
```

**Response (Success):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

**Response (Failure — 401):**

```json
{
  "detail": "Incorrect username or password"
}
```

---

### Documents

#### `POST /api/documents/upload` (Admin)

Upload and ingest a new document.

**Headers:** `Authorization: Bearer <token>`

**Request:** `multipart/form-data`

- `file`: The document file (PDF, DOCX, TXT, MD)
- `metadata` (optional): JSON string with additional metadata

**Response (202 Accepted):**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "filename": "Q3_Report.pdf",
  "status": "processing",
  "message": "Document uploaded successfully. Ingestion in progress."
}
```

#### `GET /api/documents` (Admin)

List all documents with pagination and status filter.

**Headers:** `Authorization: Bearer <token>`

**Query Params:** `?status=ready&skip=0&limit=20`

**Response:**

```json
{
  "documents": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "filename": "Q3_Report.pdf",
      "status": "ready",
      "chunk_count": 42,
      "created_at": "2026-05-05T14:30:00Z",
      "metadata": {}
    }
  ],
  "total": 15
}
```

#### `DELETE /api/documents/{id}` (Admin)

Delete document and all associated vectors/chunks.

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**

```json
{
  "message": "Document and associated data deleted successfully."
}
```

#### `POST /api/documents/reprocess/{id}` (Admin)

Re-ingest an existing document (e.g., after fixing a failed ingestion).

**Headers:** `Authorization: Bearer <token>`

**Response (202 Accepted):**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "processing",
  "message": "Document re-ingestion started."
}
```

---

### Chat

#### `POST /api/chat` (Public)

Query the RAG system and receive an answer.

**Request:**

```json
{
  "query": "What is the budget for Q3?",
  "session_id": "optional-session-uuid"
}
```

**Response:**

```json
{
  "response": "Based on the Q3 Strategy Report, the budget allocated is $2.4M for R&D initiatives.",
  "session_id": "sess-1234-uuid",
  "sources": []
}
```

#### `POST /api/admin/chat` (Admin)

Query with source attribution for admin preview.

**Headers:** `Authorization: Bearer <token>`

**Request:**

```json
{
  "query": "What is the budget for Q3?",
  "session_id": "optional-session-uuid"
}
```

**Response:**

```json
{
  "response": "Based on the Q3 Strategy Report, the budget allocated is $2.4M for R&D initiatives.",
  "session_id": "sess-1234-uuid",
  "sources": [
    {
      "type": "text",
      "content_preview": "The R&D budget for Q3 is allocated at $2.4M...",
      "document": "Q3_Report.pdf",
      "score": 0.89
    },
    {
      "type": "image",
      "image_preview": "base64...",
      "document": "Q3_Report.pdf",
      "description": "Budget allocation chart showing $2.4M for R&D"
    }
  ]
}
```

---

### Admin

#### `GET /api/admin/stats` (Admin)

Get system statistics for dashboard.

**Headers:** `Authorization: Bearer <token>`

**Response:**

```json
{
  "total_documents": 15,
  "ready_documents": 12,
  "failed_documents": 2,
  "processing_documents": 1,
  "total_chunks": 342,
  "total_queries": 127
}
```

---

## 11. Success Criteria

### MVP Success Definition

The MVP is successful when an admin can upload a company PDF, wait for processing, and an end user can receive an accurate, grounded answer about that document's content via the chat interface — all while running completely locally.

### Functional Requirements ✅

**Document Management**

- ✅ Admin can upload PDF, DOCX, TXT, and MD files
- ✅ Uploaded documents are automatically ingested (text, tables, images extracted)
- ✅ Document status transitions: `uploaded` → `processing` → `ready` (or `failed`)
- ✅ Admin can view all documents with status badges
- ✅ Admin can delete documents (removes from Qdrant + docstore + DB)
- ✅ Admin can reprocess failed documents

**Chat Functionality**

- ✅ End users can query via `/api/chat` without authentication
- ✅ Admin can query via `/api/admin/chat` with source attribution
- ✅ Responses are grounded in retrieved document chunks (RAG pattern)
- ✅ Multimodal queries work (text + images + tables)

**System Reliability**

- ✅ All data persists across container restarts (Qdrant + PostgreSQL)
- ✅ JWT authentication protects admin endpoints
- ✅ Ollama runs locally with required models (llama3.2, llava, qwen3-embedding)

### Quality Indicators

| Metric                     | Target        | Measurement                       |
| -------------------------- | ------------- | --------------------------------- |
| **Ingestion Success Rate** | >95%          | (ready_docs / total_docs) \* 100  |
| **Chat Response Time**     | <5 seconds    | End-to-end from query to response |
| **Retrieval Relevance**    | Manual review | Admin chat preview with sources   |
| **System Uptime**          | >99%          | During testing period             |
| **Answer Grounding**       | 100%          | Responses cite source documents   |

### User Experience Goals

- Admin can upload a document in <3 clicks
- Document ingestion status is clearly visible (processing spinner → green checkmark)
- Chat interface responds in natural language, not raw document text
- Sources are clearly displayed in admin chat preview
- Login flow is seamless (redirect after successful auth)

---

## 12. Implementation Phases

### Phase 1: Backend Core + RAG Pipeline

**Goal:** Port notebook RAG pipeline to production-grade FastAPI backend with Qdrant + PostgreSQL.

**Deliverables:**

- ✅ FastAPI app skeleton (`main.py`, CORS, error handlers)
- ✅ Pydantic Settings config (`config.py`)
- ✅ JWT auth system (`security.py`, `auth.py`)
- ✅ Port `langchain_multimodal.ipynb` pipeline to `rag/` modules:
  - ✅ `ingestion.py` — Unstructured-based PDF/DOCX parsing
  - ✅ `summarizer.py` — Ollama-based text/image summarization
  - ✅ `embeddings.py` — OllamaEmbeddings (qwen3-embedding:0.6b)
  - ✅ `retriever.py` — Qdrant + PostgresByteStore (replaces ChromaDB + InMemoryStore)
  - ✅ `pipeline.py` — Full RAG chain with multimodal support
  - ✅ `models.py` — Ollama LLM init (llama3.2, llava)
- ✅ PostgreSQL models (`users`, `documents`)
- ✅ Document upload + ingestion API (`documents.py`)
- ✅ Chat API (`chat.py`)
- ✅ Admin stats API (`admin.py`)

**Validation Criteria:**

- `POST /api/auth/login` returns valid JWT
- `POST /api/documents/upload` ingests a PDF and returns `ready` status
- `POST /api/chat` returns grounded answer for ingested document
- Data persists after container restart (Qdrant + PostgreSQL)

**Estimated Timeline:** 2-3 weeks

---

### Phase 2: Frontend-Admin (Vite + React)

**Goal:** Build admin dashboard, document management, and chat preview interface.

**Deliverables:**

- ✅ Vite + React + TypeScript project scaffold with shadcn/ui
- ✅ Feature-based folder structure (`features/auth/`, `features/dashboard/`, `features/documents/`, `features/chat/`)
- ✅ Each feature owns its own `schema/` (zod DTOs), `components/` (forms, displays), and `api/` (API calls)
- ✅ Shared `lib/api-client.ts` — Axios instance with JWT interceptor
- ✅ Login page (`LoginPage.tsx`) with shadcn form + react-hook-form + zod validation
- ✅ Dashboard page (`DashboardPage.tsx`) with stats cards
- ✅ Documents page (`DocumentsPage.tsx`) with drag-and-drop upload zone + document table with status/actions
- ✅ Chat preview page (`ChatPage.tsx`) with message list + source attribution panel
- ✅ Auth context (`AuthContext.tsx`) for token storage in localStorage
- ✅ Protected route wrapper for authenticated pages
- ✅ Centralized router (`router.tsx`) with React Router v6
- ✅ React Query for server state fetching and caching

**Validation Criteria:**

- Admin can log in and see JWT stored in localStorage
- Admin can upload document via drag-and-drop
- Document table updates automatically after upload
- Admin can delete document and see confirmation
- Admin chat shows sources when toggle is enabled

**Estimated Timeline:** 2-3 weeks

---

### Phase 3: Docker Compose + Integration

**Goal:** Containerize all services and orchestrate with Docker Compose.

**Deliverables:**

- ✅ `docker-compose.yml` with all 5 services (Ollama, Qdrant, PostgreSQL, Backend, Frontend)
- ✅ `backend/Dockerfile` (Python, FastAPI, Uvicorn)
- ✅ `frontend-admin/Dockerfile` (multi-stage: Node build → Nginx serve)
- ✅ Volume definitions for data persistence (qdrant_data, pg_data, ollama_data)
- ✅ Ollama model auto-pull on startup (llama3.2, llava, qwen3-embedding)
- ✅ Environment variable injection via `.env`
- ✅ CORS configuration for frontend-backend communication
- ✅ Health checks for dependent services

**Validation Criteria:**

- `docker compose up` brings up entire stack
- All models auto-pull to Ollama on first run
- Data persists after `docker compose down && docker compose up`
- Frontend can communicate with backend (login, upload, chat)

**Estimated Timeline:** 1 week

---

### Phase 4: Testing & Polish

**Goal:** End-to-end testing, error handling, and UX polish.

**Deliverables:**

- ✅ End-to-end test: upload → ingest → query → verify answer
- ✅ Error handling: failed ingestion, Ollama down, Qdrant unreachable
- ✅ Loading states and error toasts in frontend
- ✅ File validation (extension, size, magic bytes)
- ✅ README with setup instructions
- ✅ PRD.md (this document)

**Validation Criteria:**

- Happy path works: upload PDF → query → get correct answer
- Sad path handled: Ollama offline → user sees "Service temporarily unavailable"
- File upload rejects invalid files with clear error message
- README enables new developer to set up project in <30 minutes

**Estimated Timeline:** 1 week

---

**Total MVP Timeline Estimate:** 6-8 weeks

---

## 13. Future Considerations

### Post-MVP Enhancements

**Chat Interface**

- 🔮 Embeddable chat widget (vanilla JS, ~15KB) for company website
- 🔮 Streaming responses (token-by-token via SSE or WebSockets)
- 🔮 Conversation history stored per session
- 🔮 Thumbs up/down feedback on responses
- 🔮 Follow-up question suggestions

**Document Management**

- 🔮 Document versioning (track updates to same file)
- 🔮 Bulk document upload (multi-file drag-and-drop)
- 🔮 Document tagging and categorization
- 🔮 Scheduled re-ingestion (detect file changes)

**RAG Pipeline Improvements**

- 🔮 Hybrid search (BM25 keyword + vector) via Qdrant sparse vectors
- 🔮 Reranking with cross-encoder for better top-1 accuracy
- 🔮 HyDE (Hypothetical Document Embeddings) for query expansion
- 🔮 Multi-query retrieval (auto-generate sub-queries)
- 🔮 Semantic chunking (topic-boundary-aware splitting)

**Analytics & Monitoring**

- 🔮 Query volume tracking (daily/weekly/monthly)
- 🔮 Popular questions identification
- 🔮 Unanswered question alerts (no relevant chunks found)
- 🔮 OpenTelemetry tracing across RAG pipeline stages
- 🔮 Grafana dashboards (latency, recall, cost)

**Integrations**

- 🔮 SharePoint connector for automatic document sync
- 🔮 Google Drive / OneDrive connector
- 🔮 Slack bot for internal Q&A
- 🔮 Webhook support (notify on document update)

**Advanced Features**

- 🔮 Multi-tenant support (per-department document isolation)
- 🔮 Multi-user roles (viewer, editor, admin)
- 🔮 Knowledge graph integration (Neo4j) for entity relationships
- 🔮 Agentic RAG (multi-hop reasoning across documents)
- 🔮 Fine-tuned embedding models for domain-specific vocabulary

---

## 14. Risks & Mitigations

### Risk 1: Ollama Performance on Limited Hardware

**Risk:** Local LLM inference (llama3.2:3b, llava:7b) may be slow on CPU-only machines, causing >10s chat response times.

**Impact:** High — poor user experience, may make system unusable for non-technical users.

**Mitigation Strategies:**

- Use quantized models (Q4_K_M) for faster inference on CPU
- Set `num_ctx=2048` (smaller context window) to reduce memory and latency
- Add timeout/retry logic in RAG pipeline
- Document minimum hardware requirements (recommend 16GB RAM, ideally GPU)
- Future: add option to switch to cloud LLM (OpenAI/Groq) for better performance

---

### Risk 2: Unstructured Library Installation Complexity

**Risk:** `unstructured` with PDF/DOCX support requires system dependencies (poppler-utils, tesseract, libmagic) that may fail in Docker or certain OS environments.

**Impact:** Medium — blocks document ingestion, core functionality broken.

**Mitigation Strategies:**

- Use pre-built Docker image with all system deps (or multi-stage build)
- Pin `unstructured` version to avoid breaking changes
- Provide fallback parsing (PyPDF2/PyMuPDF) if `unstructured` fails
- Document system dependencies clearly in README
- Test ingestion in Docker environment early (Phase 1)

---

### Risk 3: Qdrant + PostgreSQL Integration Complexity

**Risk:** `MultiVectorRetriever` with `PostgresByteStore` may have version compatibility issues or unclear API differences from notebook's `InMemoryStore`.

**Impact:** Medium — blocks migration from prototype to production.

**Mitigation Strategies:**

- Prototype `PostgresByteStore` integration in isolation before full migration
- Pin `langchain-postgres` and `qdrant-client` versions
- Have fallback plan: use `LocalFileStore` (filesystem-backed) if PostgreSQL docstore fails
- Reference working examples: `langchain_postgres.PostgresByteStore` with `byte_store` param in `MultiVectorRetriever`
- Write migration script to transfer data from InMemoryStore → PostgresByteStore

---

### Risk 4: Document Ingestion Failures (Silent Failures)

**Risk:** Some PDFs/DOCX files may fail during `unstructured` partitioning (encrypted PDFs, scanned images without OCR, corrupted files), leaving documents in `failed` state without clear error messages.

**Impact:** Medium — admin frustration, unclear debugging path.

**Mitigation Strategies:**

- Capture and store detailed error messages in `documents` table
- Return specific error codes/messages to frontend
- Add OCR fallback for scanned PDFs (Tesseract via `unstructured` strategy="ocr")
- Add `partition_pdf` with `infer_table_structure=True` to handle complex tables
- Admin UI shows error details on hover/click of "Failed" badge

---

### Risk 5: LLM Hallucination / Ungrounded Answers

**Risk:** Despite RAG pattern, the LLM may ignore retrieved context or hallucinate information not present in documents, especially with `llama3.2:3b` (smaller model).

**Impact:** High — undermines trust in system, core value proposition broken.

**Mitigation Strategies:**

- Strong system prompt: "Answer ONLY from the provided context. If context is insufficient, say 'I don't have enough information to answer this question.'"
- Return source chunks to user (admin chat) for verification
- Use `temperature=0` for deterministic, fact-based responses
- Consider upgrading to larger model (llama3.1:8b) if hallucination is frequent
- Add "confidence" threshold: if top-1 similarity score < 0.7, return "I'm not confident in the answer"

---

## 15. Appendix

### Related Documents

- `backend/rag/notebooks/langchain_multimodal.ipynb` — Prototype RAG pipeline (validated, working)
- `backend/rag/pipeline/data_ingestion.py` — Existing (LlamaIndex-based) ingestion code
- `backend/rag/pipeline/file_loader.py` — Existing file loader (Docling-based)
- `backend/rag/pipeline/embeder.py` — Existing embedding code (SentenceTransformer)
- `backend/rag/pipeline/store.py` — Existing ChromaDB store (to be replaced)

### Key Dependencies (with Links)

- **LangChain:** https://python.langchain.com/docs/get_started/introduction
- **Qdrant:** https://qdrant.tech/documentation/
- **Ollama:** https://ollama.com/library
- **Unstructured:** https://unstructured.io/docs/introduction
- **FastAPI:** https://fastapi.tiangolo.com/
- **Vite:** https://vitejs.dev/guide/
- **PostgreSQL:** https://www.postgresql.org/docs/16/index.html
- **LangChain Qdrant:** https://python.langchain.com/docs/integrations/vectorstores/qdrant/
- **LangChain PostgreSQL Store:** https://python.langchain.com/docs/integrations/stores/postgres/

### Repository Structure (Current State)

```
/home/alphaleonis/Dev/Project/Learn/quaestio/
├── backend/
│   ├── rag/
│   │   ├── notebooks/
│   │   │   ├── langchain_multimodal.ipynb  ← Validated RAG pipeline
│   │   │   ├── hierarchical_chunking.ipynb
│   │   │   ├── late-chunking.ipynb
│   │   │   └── semantic_chunking.ipynb
│   │   ├── pipeline/  ← Existing code (LlamaIndex-based, to be refactored)
│   │   └── notebooks/chroma_db/  ← Existing ChromaDB (to be replaced with Qdrant)
│   └── data/
│       ├── raw/  ← Test documents (PDF, DOCX, MD)
│       └── processed/  ← Markdown exports
├── frontend-admin/  ← To be created (Vite + React)
└── .venv/  ← Python virtual environment
```

### Key Research Findings (2026)

- **ChromaDB** is excellent for prototyping but not production-grade (no replication, single-node, limited concurrency)
- **Qdrant** is the best self-hosted option for production RAG — Rust-based, HNSW indexing, 3ms p50 latency
- **PostgresByteStore** replaces InMemoryStore for persistent docstore in MultiVectorRetriever
- **Single PostgreSQL container** can serve both relational data (users, docs) AND docstore (key-value) — no need for 2 containers
- **Ollama local-only** meets privacy requirement — no external API calls for core functionality

---

_Document Version:_ 1.0  
_Created:_ 2026-05-05  
_Authors:_ AI Assistant (based on conversation with user)  
_Next Review:_ After Phase 1 completion
