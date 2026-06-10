# Phase 1 Implementation: Backend Core + Production RAG Pipeline

## Accomplishments

- **MultiVectorRetriever** with Qdrant (vector store) + PostgreSQL `SqlByteStore` via `EncoderBackedStore` (docstore) — replaces notebook's ChromaDB + InMemoryStore
- **Document ingestion pipeline** using `unstructured` (PDF/DOCX/TXT/MD) with text, table, and image extraction
- **Summarization chain** for texts (llama3.2), tables (llama3.2), and images (llava) — replicates notebook pattern
- **RAG query chain**: `retriever | parse_docs | build_prompt | llm | StrOutputParser()` — exact notebook flow
- **JWT auth** with single admin from env var (`ADMIN_PASSWORD_HASH`) — secure admin-only endpoints
- **Full REST API**: document upload (202 async), paginated list, delete (cleans Qdrant + docstore), reprocess, public + admin chat, admin stats
- **Validation layer**: file extension check, size limit, magic bytes validation
- **15 tests** covering auth, config, documents, ingestion, and security — all passing
- **Environment**: `.env.example` as single source of truth for required vars; `.env` gitignored

## Aligned with Plan/PRD

| Requirement                                     | Status                                       |
| ----------------------------------------------- | -------------------------------------------- |
| Qdrant vector store replacing ChromaDB          | Done                                         |
| Persistent docstore (PostgreSQL)                | Done (via SqlByteStore + EncoderBackedStore) |
| MultiVectorRetriever with doc_id id_key         | Done                                         |
| Ollama embeddings (qwen3-embedding:0.6b)        | Done                                         |
| JWT admin authentication                        | Done                                         |
| Document CRUD (upload, list, delete, reprocess) | Done                                         |
| Public + admin chat endpoints                   | Done                                         |
| Admin stats (doc counts, chunk count)           | Done                                         |
| Background ingestion with status tracking       | Done                                         |
| File extension + size validation                | Done                                         |
| 15 tests passing                                | Done                                         |

## Deviations from PRD (Intentional)

| PRD Spec                                    | Actual Implementation                                             | Rationale                                                                                                                                  |
| ------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `langchain_postgres.PostgresByteStore`      | Custom `SqlByteStore` wrapped in `EncoderBackedStore`             | Functionally identical `ByteStore` interface; reuses existing SQLAlchemy session pattern instead of adding `langchain-postgres` dependency |
| `"items"` key in list response              | Changed to `"documents"`                                          | Aligned with PRD spec during final cleanup pass                                                                                            |
| `"metadata_json"` (string) in list response | Changed to `"metadata"` (parsed JSON object)                      | Frontend-friendly; client receives dict not string                                                                                         |
| Upload response had no `"message"`          | Added `"Document uploaded successfully. Ingestion in progress."`  | Matches PRD spec                                                                                                                           |
| Reprocess returned 200                      | Changed to 202 + `"message"` field                                | Async operation should signal accepted, not immediate completion                                                                           |
| Delete said `"Document deleted"`            | Changed to `"Document and associated data deleted successfully."` | Matches PRD spec                                                                                                                           |
| Public chat omitted `sources`               | Now returns `sources` (same as admin)                             | Consistent interface; frontend always gets the field                                                                                       |
| Admin stats missing `total_queries`         | Added `"total_queries": 0`                                        | Placeholder for future query tracking                                                                                                      |
| No magic bytes validation                   | Added file signature check (PDF, DOCX/DOC)                        | Security hardening per PRD security section                                                                                                |
| `docker-compose.yml` with 5 services        | Not created                                                       | Ollama runs natively (user preference); Qdrant + PostgreSQL managed separately                                                             |
| `POSTGRES_USER/PASSWORD/DB` in config       | Removed; only `POSTGRES_URL`                                      | Single connection string is simpler and less error-prone                                                                                   |
| Admin `User` table in PostgreSQL            | Not used; auth via env `ADMIN_PASSWORD_HASH`                      | MVP simplicity — single admin, no DB lookup needed                                                                                         |

## Key Design Decisions

1. **SqlByteStore over PostgresByteStore**: The custom `SqlByteStore` in `app/db/store.py` implements the same `ByteStore` interface (mset/mget/mdelete) using the project's existing SQLAlchemy session. `MultiVectorRetriever._shim_docstore` auto-wraps it in `EncoderBackedStore` for Document serialization. This avoided adding `langchain-postgres` while keeping the architecture identical.

2. **Ollama native, not containerized**: The plan assumed Docker Compose for all services, but Ollama runs natively. The backend uses `OLLAMA_BASE_URL` to point at the host. Qdrant and PostgreSQL run in Docker.

3. **Single env var for PostgreSQL**: Removed `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` from config. The `POSTGRES_URL` connection string is sufficient and eliminates redundancy.

4. **ADMIN_PASSWORD_HASH over JWT_SECRET_KEY for auth**: The plan originally used `JWT_SECRET_KEY` as both the JWT signing key and the password hash placeholder. Separated into `ADMIN_PASSWORD_HASH` (for login verification) + `JWT_SECRET_KEY` (for token signing) for proper security boundaries.

5. **Auth uses `pwdlib` for password hashing**: Instead of storing plaintext passwords in env or querying a `users` table, the admin password hash is set via `ADMIN_PASSWORD_HASH` env var, verified with `pwdlib` (bcrypt).

## Files Created/Modified

**Core:**

- `backend/app/main.py` — FastAPI app entry point
- `backend/app/core/config.py` — Pydantic Settings
- `backend/app/core/security.py` — JWT + password hashing
- `backend/app/core/deps.py` — FastAPI dependencies
- `backend/app/db/session.py` — SQLAlchemy engine + session
- `backend/app/db/models/__init__.py` — Base + create_tables
- `backend/app/db/models/document.py` — Document table
- `backend/app/db/models/user.py` — User table (defined but unused)
- `backend/app/db/store.py` — Custom SqlByteStore

**API:**

- `backend/app/api/auth.py` — POST /api/auth/login
- `backend/app/api/documents.py` — Upload, list, delete, reprocess
- `backend/app/api/chat.py` — Public + admin chat
- `backend/app/api/admin.py` — GET /api/admin/stats

**RAG:**

- `backend/app/rag/ingestion.py` — Document ingestion via unstructured
- `backend/app/rag/summarizer.py` — Text/table/image summarization
- `backend/app/rag/embeddings.py` — OllamaEmbeddings factory
- `backend/app/rag/retriever.py` — MultiVectorRetriever + Qdrant + docstore
- `backend/app/rag/pipeline.py` — RAG query chain
- `backend/app/rag/models.py` — ChatOllama factory

**Config & Tests:**

- `backend/.env.example` — Public env var template
- `backend/tests/` — 15 tests across 5 test files
- `backend/app/api/static/` — Static assets for /docs test

## Git History

```
86db3cc feat: Phase 1 backend core — auth, RAG pipeline, API, tests
90800ca chore: remove redundant POSTGRES_USER/PASSWORD/DB fields
6bed7ce feat: align API responses with PRD spec (messages, keys, status codes)
```
