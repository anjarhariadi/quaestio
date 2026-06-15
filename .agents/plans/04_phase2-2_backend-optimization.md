# Feature: Phase 2.2 — Backend Optimization & Code Quality

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

---

## Feature Description

Comprehensive optimization pass over the Quaestio backend addressing 65+ issues identified in a critical codebase analysis report covering:

- **Infrastructure**: `.dockerignore`, `Dockerfile`, `docker-compose.yml`, `pyproject.toml`
- **Performance**: Duplicate vector search, uncached clients, N+1 DB queries, memory bloat
- **Correctness**: Hardcoded vector dimension, fragile type matching, deprecated APIs
- **Code Quality**: Dead dependencies, duplicate code, raw status strings, unused imports
- **Security**: JWT auth bypasses DB entirely, `is_active` never checked
- **Testing**: No `conftest.py`, 50MB test allocation, bare `Exception` catch

---

## User Story

As a **developer maintaining Quaestio**,
I want to **fix infrastructure, performance, correctness, and security issues across the backend**,
So that **the system is production-ready, fast, maintainable, and secure**.

---

## Problem Statement

The codebase analysis report revealed 65+ issues across all layers:

- Dev dependencies installed in production Docker image
- 3 dead dependencies pulling ~50+ transitive packages
- Duplicate Qdrant vector search doubles latency per chat query
- Retriever/LLM clients recreated on every API call (3-5 round-trips each)
- Hardcoded `size=384` vector dimension breaks if embedding model changes
- `SqlByteStore.mset` fires N+1 SQL queries (one SELECT per key)
- No `conftest.py` — 5+ copies of identical test boilerplate
- `datetime.utcnow` deprecated since Python 3.12
- `Document.status` uses raw strings vulnerable to typos
- `get_current_admin` performs zero authorization — no DB lookup, no `is_active` check
- 4 separate `SELECT COUNT(*)` instead of single `GROUP BY` query
- Duplicate `get_db()` function in two files

---

## Solution Statement

Execute a phased optimization pass:

1. **Config & Models**: Add `EMBEDDING_DIMENSION` and `ADMIN_USERNAME` to Settings, fix column types (`chunk_count` → Integer, `metadata_json` → JSONB), replace `datetime.utcnow` → `datetime.now(timezone.utc)` across 3 model files, create `DocumentStatus` enum
2. **Infrastructure**: Create `.dockerignore`, prune `pyproject.toml` deps, fix `Dockerfile` to exclude dev deps and remove build-time tools, fix `docker-compose.yml` env duplication and dev mount
3. **Database Layer**: Remove duplicate `get_db()`, fix `SqlByteStore.mset` N+1 via batch upsert, fix `yield_keys` memory via `yield_per`
4. **RAG Pipeline**: Cache retriever/vectorstore/LLM as module-level singletons, derive vector dimension from config, eliminate duplicate Qdrant query in `pipeline.py` by reusing `similarity_search_with_score` results directly
5. **Code Quality**: Add filename collision handling, replace raw status strings with enum, extract shared helpers in `documents.py`, fix `admin.py` stats with single `GROUP BY` query and proper logging
6. **Testing**: Create `conftest.py`, fix 50MB test allocation, fix bare `Exception`, remove env boilerplate from all 6 test files
7. **Security & Cleanup**: Implement DB-backed auth (look up `User` from DB, check `is_active`), make `admin_username` configurable, remove all unused imports and dead passthrough lambdas

---

## Feature Metadata

**Feature Type**: Refactor / Optimization / Bug Fix
**Estimated Complexity**: High
**Primary Systems Affected**: `backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/db/` (session, store, models), `backend/app/rag/` (retriever, pipeline, models, summarizer, ingestion), `backend/app/api/` (documents, admin, chat, auth), `backend/tests/`, `backend/Dockerfile`, `backend/pyproject.toml`, `docker-compose.yml`
**Dependencies**: None (all changes internal)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `.agents/agents/report.md` — Full codebase analysis report with all issue descriptions
- `backend/app/core/config.py` (all 40 lines) — Pydantic Settings model to extend
- `backend/app/core/security.py` (all 50 lines) — JWT auth to fix with DB lookup
- `backend/app/core/deps.py` (all 18 lines) — FastAPI DI types to update
- `backend/app/db/session.py` (all 23 lines) — Contains duplicate `get_db()`
- `backend/app/db/store.py` (all 76 lines) — `SqlByteStore` with N+1 in `mset`, memory in `yield_keys`
- `backend/app/db/models/__init__.py` (all 12 lines) — Base, create_tables
- `backend/app/db/models/document.py` — Document model: fix chunk_count, metadata_json, utcnow
- `backend/app/db/models/user.py` — User model: keep, fix utcnow
- `backend/app/db/models/docstore.py` — DocStoreEntry: fix utcnow
- `backend/app/rag/retriever.py` — Uncached, hardcoded 384, no pagination in scroll
- `backend/app/rag/pipeline.py` — Duplicate Qdrant query
- `backend/app/rag/models.py` — LLM factory, unused import
- `backend/app/rag/embeddings.py` — Embedding factory
- `backend/app/rag/summarizer.py` — Unnecessary passthrough lambdas
- `backend/app/rag/ingestion.py` — Pointless list copy, fragile str(type(...))
- `backend/app/api/documents.py` — Raw status strings, triple I/O, no filename collision, duplicate patterns
- `backend/app/api/admin.py` — 4× COUNT, silent except, placeholder total_queries
- `backend/app/api/auth.py` — Hardcoded admin_username
- `backend/app/api/chat.py` — Unused Body import, unused session_id
- `backend/app/main.py` — Entry point (read for lifespan/app patterns)
- `backend/pyproject.toml` — Dependencies to prune
- `backend/Dockerfile` — Dev deps, gcc, tesseract-ocr-ind
- `docker-compose.yml` — Env duplication, dev mount, gRPC port
- `backend/.env.example` — Config template
- `backend/tests/*.py` (6 files) — All test files to refactor

### Files to Create

- `.dockerignore` — Root-level build context filter
- `backend/tests/conftest.py` — Centralized test configuration

### Files to Modify

- `backend/app/core/config.py` — Add `EMBEDDING_DIMENSION`, `ADMIN_USERNAME`
- `backend/app/core/security.py` — Fix `get_current_admin` for DB-backed auth
- `backend/app/core/deps.py` — Update `CurrentAdmin` type if needed
- `backend/app/db/session.py` — Remove duplicate `get_db()`
- `backend/app/db/store.py` — Fix `mset` N+1, fix `yield_keys` streaming
- `backend/app/db/models/__init__.py` — Export DocumentStatus if kept here
- `backend/app/db/models/document.py` — Fix column types, utcnow, add status enum
- `backend/app/db/models/user.py` — Fix utcnow
- `backend/app/db/models/docstore.py` — Fix utcnow
- `backend/app/rag/retriever.py` — Cache, use EMBEDDING_DIMENSION, fix scroll pagination
- `backend/app/rag/pipeline.py` — Fix duplicate query, remove unused import
- `backend/app/rag/models.py` — Cache LLM, remove unused import
- `backend/app/rag/embeddings.py` — Cache embeddings
- `backend/app/rag/summarizer.py` — Remove passthrough lambdas
- `backend/app/rag/ingestion.py` — Fix list copy, use proper type checking
- `backend/app/api/documents.py` — Enum statuses, filename collision, helpers, remove triple I/O
- `backend/app/api/admin.py` — GROUP BY stats, logging, remove placeholder
- `backend/app/api/auth.py` — Configurable admin_username
- `backend/app/api/chat.py` — Remove unused import
- `backend/pyproject.toml` — Remove dead deps, narrow unstructured, add langchain-classic
- `backend/Dockerfile` — --no-dev, remove gcc/lang packages
- `docker-compose.yml` — Fix env, remove dev mount, remove gRPC port
- `backend/.env.example` — Add ADMIN_USERNAME, EMBEDDING_DIMENSION if needed
- `backend/tests/*.py` (6 files) — Remove env boilerplate (use conftest)

### Patterns to Follow

**Naming Conventions:**

- `snake_case` for Python functions, variables, filenames
- `PascalCase` for classes, enums
- `UPPER_CASE` for constants, env vars
- Enum values: `UPPER_CASE` (Python convention)

**Error Handling (existing pattern — `documents.py:62-70`):**

```python
except Exception:
    logger.exception("Descriptive message for %s", context_value)
    if doc:
        try:
            doc.status = "failed"
            db.commit()
        except Exception:
            logger.exception("Fallback error message")
    raise
```

**Logging Pattern (existing — `documents.py:15,63,69`):**

```python
logger = logging.getLogger(__name__)
logger.exception("Human-readable message with %s context", variable)
```

**Dependency Injection (existing — `deps.py:15`):**

```python
DbSession = Annotated[Session, Depends(get_db)]
CurrentAdmin = Annotated[Dict[str, Any], Depends(get_current_admin)]
```

**API Route Pattern (existing — `documents.py:75-76`):**

```python
@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    db: DbSession,
    _: CurrentAdmin,
    file: UploadFile = File(...),
):
```

**SQLAlchemy Model Pattern (existing — `document.py:8-18`):**

```python
class Document(Base):
    __tablename__ = "documents"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(String(50), nullable=False, default="uploaded")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

**Settings Pattern (existing — `config.py:6-40`):**

```python
class Settings(BaseSettings):
    NEW_SETTING: str = "default_value"
    model_config = SettingsConfigDict(env_file=".env", ...)

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

**Test Pattern (existing — `test_api.py:1-26`):**

```python
import os
# Override env before importing app
os.environ["JWT_SECRET_KEY"] = "..."
# ...
from app.core.config import get_settings
get_settings.cache_clear()
from app.main import app
client = TestClient(app)
```

---

## IMPLEMENTATION PLAN

### Phase 1: Config & Models

**Tasks:** Settings extensions, model fixes, enum creation

### Phase 2: Infrastructure

**Tasks:** .dockerignore, dependency pruning, Dockerfile, docker-compose

### Phase 3: Database Layer

**Tasks:** Remove duplicate get_db, fix SqlByteStore N+1 and streaming

### Phase 4: RAG Pipeline

**Tasks:** Caching, vector dimension, eliminate duplicate query

### Phase 5: Code Quality

**Tasks:** Filename collision, enum statuses, shared helpers, admin stats, chat unify

### Phase 6: Testing

**Tasks:** conftest.py, fix tests, remove boilerplate

### Phase 7: Security & Cleanup

**Tasks:** DB-backed auth, configurable username, remove unused imports/passthroughs

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

---

### TASK 1: UPDATE `config.py` — Add new settings

**UPDATE** `backend/app/core/config.py`

- **IMPLEMENT**: Add three new fields to the `Settings` class after line 25 (`MAX_FILE_SIZE_MB`):
  - `EMBEDDING_DIMENSION: int = 384` — vector dimension, derivable from embedding model
  - `ADMIN_USERNAME: str = "admin"` — configurable admin login username
- **PATTERN**: Mirror existing settings declarations (`config.py:7-25`)
- **IMPORTS**: None needed (all built-in / pydantic)
- **GOTCHA**: `EMBEDDING_DIMENSION` must match the output dimension of `OLLAMA_EMBEDDING_MODEL`. For `qwen3-embedding:0.6b` it's 384. The `OLLAMA_EMBEDDING_MODEL` default in `.env.example` is `qwen3-embedding:0.6b`.
- **VALIDATE**: Run `cd backend && uv run python -c "from app.core.config import get_settings; s = get_settings(); print(s.EMBEDDING_DIMENSION, s.ADMIN_USERNAME)"`

---

### TASK 2: UPDATE `backend/.env.example` — Document new settings

**UPDATE** `backend/.env.example`

- **IMPLEMENT**: Add after line 7 (`ADMIN_PASSWORD_HASH`):

  ```env
  # Admin login
  ADMIN_USERNAME=admin

  # Embedding
  EMBEDDING_DIMENSION=384
  ```

- **VALIDATE**: Verify file parses correctly — no syntax check needed since it's a comment/env template

---

### TASK 3: CREATE `DocumentStatus` enum

**CREATE** Add enum to `backend/app/db/models/document.py` (before the `Document` class)

- **IMPLEMENT**:

  ```python
  import enum

  class DocumentStatus(str, enum.Enum):
      UPLOADED = "uploaded"
      PROCESSING = "processing"
      READY = "ready"
      FAILED = "failed"
      PENDING = "pending"
  ```

- **PATTERN**: `str, enum.Enum` mixin so values serialize as strings naturally
- **GOTCHA**: All 5 status values must match the existing raw strings exactly: `"uploaded"`, `"processing"`, `"ready"`, `"failed"`, `"pending"`. The `"reprocessing"` string used in the response at line 201 is a display label, not a stored status; the actual status set is `"pending"`.

---

### TASK 4: UPDATE `document.py` — Fix model columns, status enum, utcnow

**UPDATE** `backend/app/db/models/document.py`

- **IMPLEMENT**:
  1. Replace `from datetime import datetime` → `from datetime import datetime, timezone`
  2. Replace `chunk_count = Column(String(50), nullable=True)` → `chunk_count = Column(Integer, nullable=True)`
  3. Replace `metadata_json = Column(Text, nullable=True)` → `metadata_json = Column(JSONB, nullable=True)`
  4. Replace `default=datetime.utcnow` → `default=datetime.now(timezone.utc)` (both `created_at` and `updated_at`)
  5. Add `from sqlalchemy import Integer` to imports
- **IMPORTS**: `from sqlalchemy import Column, String, Integer, DateTime, Text` → add `Integer, JSONB`. Add `from sqlalchemy.dialects.postgresql import UUID, JSONB`
- **GOTCHA**: `JSONB` is PostgreSQL-specific (from `sqlalchemy.dialects.postgresql`). For the `chunk_count`, update `documents.py:60` to use `int(stats.get("total_chunks", 0))` (no `str()` wrapper). The `Text` import may become unused — keep it for now as other columns might reference it, but if `metadata_json` is the only `Text` field, remove the `Text` import.
- **VALIDATE**: `cd backend && uv run python -c "from app.db.models.document import Document, DocumentStatus; print(DocumentStatus.READY.value)"`

---

### TASK 5: UPDATE `user.py` — Fix deprecated utcnow

**UPDATE** `backend/app/db/models/user.py`

- **IMPLEMENT**: Replace `from datetime import datetime` → `from datetime import datetime, timezone`. Replace `default=datetime.utcnow` → `default=datetime.now(timezone.utc)`.
- **VALIDATE**: `cd backend && uv run python -c "from app.db.models.user import User; print('OK')"`

---

### TASK 6: UPDATE `docstore.py` — Fix deprecated utcnow

**UPDATE** `backend/app/db/models/docstore.py`

- **IMPLEMENT**: Same as Task 5 — replace `datetime.utcnow` → `datetime.now(timezone.utc)`, add `timezone` import.
- **VALIDATE**: `cd backend && uv run python -c "from app.db.models.docstore import DocStoreEntry; print('OK')"`

---

### TASK 7: REMOVE unused imports across files

**UPDATE** the following files:

1. **`backend/app/rag/models.py`**: Remove line 3 (`from app.rag.embeddings import get_embeddings  # noqa: F401`) — `get_embeddings` is never called in this file.
2. **`backend/app/api/chat.py`**: Remove `Body` from line 2 (`from fastapi import APIRouter, Body`).
3. **`backend/app/rag/pipeline.py`**: Remove `List` from line 1 (`from typing import Dict, Any, List`). Remove `from base64 import b64decode` if `b64decode` is unused (check — it's used in `parse_docs` at line 21, so KEEP `b64decode`). Only remove `List`.
4. **`backend/app/rag/ingestion.py`**: Remove line 59 pointless list copy — change `"images": [img for img in images]` → `"images": images`.

- **VALIDATE**: `cd backend && uv run python -c "from app.main import app; print('no import errors')"` — verify no ImportError from removed symbols.

---

### TASK 8: CREATE `.dockerignore`

**CREATE** `.dockerignore` (project root)

- **IMPLEMENT**:

```
__pycache__
*.py[cod]
*.egg-info
.venv
.git
.gitignore
.env
.env.*
data/
node_modules/
dist/
build/
.agents/
*.md
Dockerfile
docker-compose.yml
Makefile
```

- **GOTCHA**: `uv.lock` and `pyproject.toml` must NOT be in .dockerignore — they're needed by the Dockerfile for `uv sync`
- **VALIDATE**: `cat .dockerignore` — verify file exists and has correct content

---

### TASK 9: UPDATE `pyproject.toml` — Prune dependencies

**UPDATE** `backend/pyproject.toml`

- **IMPLEMENT**: Remove these 3 lines entirely:
  - `"langchain-community>=0.3.0",` (line 19)
  - `"langchain-postgres>=0.0.17",` (line 27)
  - `"langchain-unstructured>=0.1.0",` (line 30)

- **IMPLEMENT**: Change `"unstructured[all-docs]>=0.11.0",` → `"unstructured[pdf,docx,md]>=0.11.0",`

- **IMPLEMENT**: Add `"langchain-classic>=0.0.2",` — this is imported at `retriever.py:6-7` as `langchain_classic` but not listed in dependencies (only available transitively). Pin a minimum version.

- **GOTCHA**: `langchain-community` is removed because no file in `app/` imports from it. Verify: `cd backend && uv run python -c "from app.main import app; print('OK')"`. If any import error occurs, add back the needed dep.
- **VALIDATE**: After changes, run `cd backend && uv sync --frozen` (or you might need to do `cd backend && uv sync` first to regenerate uv.lock). This command will likely fail on `uv sync --frozen` because uv.lock is stale — run `cd backend && uv lock && uv sync` to regenerate lockfile. Then run tests: `cd backend && uv run pytest` (may need infra, test what you can).

---

### TASK 10: UPDATE `Dockerfile` — Production hardening

**UPDATE** `backend/Dockerfile`

- **IMPLEMENT 1** (line 20): Change `RUN uv sync --frozen` → `RUN uv sync --frozen --no-dev`
- **IMPLEMENT 2** (line 13): Remove `tesseract-ocr-ind` from apt-get install (saves 50-100MB). If the user needs Indonesian OCR, document that it can be added back. For now, remove to reduce image size.
- **IMPLEMENT 3** (line 15): Add `&& apt-get remove -y gcc libmagic-dev && apt-get autoremove -y` before `&& rm -rf /var/lib/apt/lists/*` to remove build-time tools from final image.
- **GOTCHA**: `libmagic-dev` is needed at build time for `unstructured` but not at runtime. If `unstructured` requires `libmagic.so` at runtime, keep `libmagic1` (runtime library) but remove `-dev` package. Add `libmagic1` to the install list if needed, or just remove `gcc` but keep `libmagic-dev`. Safer: only remove `gcc`.
- **VALIDATE**: `docker build -t quaestio-backend-test -f backend/Dockerfile backend/` — should succeed. Then `docker run --rm quaestio-backend-test uv run python -c "from app.main import app; print('OK')"` — should work.

---

### TASK 11: UPDATE `docker-compose.yml` — Fix environment and volume issues

**UPDATE** `docker-compose.yml`

- **IMPLEMENT 1** (lines 27-32 for `postgres` service): Remove `env_file: .env` (line 11 for qdrant too). The `environment` block already sets the values. Having both is redundant and can cause confusion about which takes precedence. For `postgres`, the `environment` block already has `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`. Remove `env_file: - .env` from qdrant (line 11-12) and postgres (line 27-28).
- **IMPLEMENT 2** (line 57): Change `- DEBUG=True` → `- DEBUG=${DEBUG:-False}` to pull from env file instead of hardcoding.
- **IMPLEMENT 3** (line 8): Remove `- "6334:6334"` from qdrant ports — gRPC port is not used by backend.
- **IMPLEMENT 4** (line 59): Remove `- ./backend:/app` volume mount — this is a development pattern (overwrites Dockerfile build). Keep `- ./backend/data:/app/data` for file persistence.
- **VALIDATE**: `docker compose config` — should parse without errors. Manual check: verify that exposed ports, volumes, and env vars are correct.

---

### TASK 12: REMOVE duplicate `get_db` from `session.py`

**UPDATE** `backend/app/db/session.py`

- **IMPLEMENT**: Remove lines 17-23 (the `get_db()` function). Keep only `engine`, `SessionLocal`, and their imports. The canonical `get_db()` lives in `deps.py`.
- **GOTCHA**: Verify that no file imports `get_db` from `session.py`. Check: `cd backend && uv run python -c "from app.db.session import get_db"` — should fail with ImportError after removal. If something imports from there, update the import to `from app.core.deps import get_db`.
- **VALIDATE**: `cd backend && uv run python -c "from app.core.deps import get_db; print('OK')"`

---

### TASK 13: FIX `SqlByteStore.mset` — Eliminate N+1 query

**UPDATE** `backend/app/db/store.py`

- **IMPLEMENT**: Rewrite `mset` method (lines 27-49) to use batch upsert:

```python
def mset(self, key_value_pairs: List[Tuple[str, bytes]]):
    session = self._get_session()
    try:
        keys = [kv[0] for kv in key_value_pairs]
        existing = {
            row.key
            for row in session.query(DocStoreEntry.key).filter(
                DocStoreEntry.key.in_(keys),
                DocStoreEntry.collection == self.collection,
            ).all()
        }
        for key, value in key_value_pairs:
            if key in existing:
                session.query(DocStoreEntry).filter(
                    DocStoreEntry.key == key,
                    DocStoreEntry.collection == self.collection,
                ).update({"value": value})
            else:
                session.add(DocStoreEntry(
                    key=key, value=value, collection=self.collection,
                ))
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
```

- **RATIONALE**: Original code did one SELECT per key-value pair (N queries for N items). New code does one batch SELECT to find existing keys, then bulk update/insert.
- **GOTCHA**: `DocStoreEntry.value` is `LargeBinary` — `value` parameter will be `bytes`. Ensure encoding matches. The current code stores `Document.page_content` which for text docs is `str.encode()` or raw bytes for images.
- **VALIDATE**: `cd backend && uv run python -c "from app.db.store import SqlByteStore; s = SqlByteStore('test'); s.mset([('k1', b'v1'), ('k2', b'v2')]); r = s.mget(['k1', 'k2']); print(r); s.mdelete(['k1', 'k2'])"` — requires running PostgreSQL.

---

### TASK 14: FIX `SqlByteStore.yield_keys` — Stream instead of load all

**UPDATE** `backend/app/db/store.py`

- **IMPLEMENT**: Change line 73 `for (key,) in query.all():` → `for (key,) in query.yield_per(100):`
- **RATIONALE**: `.all()` loads every key into memory before yielding. `yield_per(100)` streams 100 at a time.
- **VALIDATE**: Visual inspection — run the module import check: `cd backend && uv run python -c "from app.db.store import SqlByteStore; print('OK')"`

---

### TASK 15: CACHE retriever, vectorstore, LLM, embeddings as singletons

**UPDATE** `backend/app/rag/retriever.py`

- **IMPLEMENT 1**: Add `@lru_cache(maxsize=1)` decorator to `init_vectorstore` function (line 12).

```python
from functools import lru_cache

@lru_cache(maxsize=1)
def init_vectorstore(collection_name: str = "multi_modal_rag"):
```

- **GOTCHA**: `QdrantClient` is thread-safe and connection-pooling. Caching with `lru_cache` on the function means the same client/vectorstore is reused across requests. However, `collection_exists` check happens once and creates collection if needed. After caching, the collection check only runs on the first call.

- **IMPLEMENT 2**: Add `@lru_cache(maxsize=1)` to `init_retriever` as well.

**UPDATE** `backend/app/rag/embeddings.py`

- **IMPLEMENT**: Add `@lru_cache(maxsize=1)` to `get_embeddings()` function.

**UPDATE** `backend/app/rag/models.py`

- **IMPLEMENT**: Add `@lru_cache(maxsize=2)` to `get_llm()` function — cache at most 2 instances (one for Chat, one for Summarize, as they use different models).

```python
from functools import lru_cache

@lru_cache(maxsize=2)
def get_llm(task: TaskType = TaskType.Chat, temperature: float = 0):
```

**UPDATE** `backend/app/rag/summarizer.py`

- **IMPLEMENT**: Add `@lru_cache(maxsize=2)` to both `get_text_summarizer()` and `get_image_summarizer()` — each creates a chain that includes a model; cache so they're built once.

- **VALIDATE**: `cd backend && uv run python -c "from app.rag.models import get_llm, TaskType; from app.rag.embeddings import get_embeddings; from app.rag.retriever import init_retriever; llm1 = get_llm(TaskType.Chat); llm2 = get_llm(TaskType.Chat); print('same llm:', llm1 is llm2)"` — should print `True`.

---

### TASK 16: FIX hardcoded vector dimension in `retriever.py`

**UPDATE** `backend/app/rag/retriever.py`

- **IMPLEMENT**: Change line 25 from `vectors_config=VectorParams(size=384, distance=Distance.COSINE)` → `vectors_config=VectorParams(size=settings.EMBEDDING_DIMENSION, distance=Distance.COSINE)`
- **IMPORTS**: `settings` is already imported via `get_settings()` at line 15. Ensure `settings` variable is accessible — it's already defined at line 15 (`settings = get_settings()`).
- **GOTCHA**: If the collection already exists with dimension 384, changing this value won't retroactively alter the existing collection. Qdrant collection dimensions are immutable after creation. The fix is for new collections only. This is acceptable — document in a comment.
- **VALIDATE**: `cd backend && uv run python -c "from app.core.config import get_settings; s = get_settings(); print('dimension:', s.EMBEDDING_DIMENSION)"` — should print 384 (or whatever is configured).

---

### TASK 17: ELIMINATE duplicate Qdrant query in `pipeline.py`

**UPDATE** `backend/app/rag/pipeline.py`

**This is the most impactful performance fix.** The current code:

1. Line 56: Calls `vectorstore.similarity_search_with_score(question, k=3)` — ONE Qdrant query
2. Lines 69-77: LCEL chain calls `retriever.invoke(q)` which does ANOTHER similarity search — TWO Qdrant queries

**Rewrite `query_rag` to use the first query's results directly**, eliminating the LCEL chain entirely.

- **IMPLEMENT**: Replace the LCEL chain (lines 69-77) with direct processing:

```python
async def query_rag(question: str) -> Dict[str, Any]:
    retriever = init_retriever()
    llm = get_llm(task=TaskType.Chat)
    vectorstore = retriever.vectorstore

    docs_with_scores = []
    try:
        docs_with_scores = vectorstore.similarity_search_with_score(question, k=3)
    except Exception:
        logger.warning("Vector search failed (no documents indexed yet)")

    if not docs_with_scores:
        return {"response": "No documents have been indexed yet. Upload a document first.", "sources": []}

    # Use retrieved docs directly — NO second Qdrant call
    retrieved_docs = [doc for doc, _ in docs_with_scores]
    parsed = parse_docs(retrieved_docs)

    prompt = build_prompt({"context": parsed, "question": question})
    response = await llm.ainvoke(prompt)
    response_text = response.content if hasattr(response, 'content') else str(response)

    # Build sources with scores (same logic as before, preserved)
    docstore = retriever.docstore
    doc_ids = [doc.metadata.get("doc_id") for doc, _ in docs_with_scores]
    originals = {}
    valid_ids = [did for did in doc_ids if did]
    if valid_ids:
        fetched = docstore.mget(valid_ids)
        for did, orig in zip(valid_ids, fetched):
            originals[did] = orig

    sources = []
    for doc, score in docs_with_scores:
        source = {
            "content_preview": doc.page_content[:200],
            "type": doc.metadata.get("type", "text"),
            "document": doc.metadata.get("filename", "unknown"),
            "score": round(score, 4),
        }
        if source["type"] == "image":
            doc_id = doc.metadata.get("doc_id")
            original = originals.get(doc_id)
            if original and hasattr(original, 'page_content'):
                img = original.page_content
                if isinstance(img, bytes):
                    img = img.decode("ascii", errors="ignore")
                source["image_preview"] = img.strip()
        sources.append(source)

    return {"response": response_text, "sources": sources}
```

- **IMPORTS**: Add `import logging` at top of file. Add `logger = logging.getLogger(__name__)` after imports.
- **GOTCHA**: The `StrOutputParser` is no longer needed (we're using `llm.ainvoke` directly which returns an `AIMessage`). Remove the `StrOutputParser` import. Keep `ChatPromptTemplate`, `HumanMessage`, `RunnableLambda`, `RunnablePassthrough` only if still referenced (they won't be after removing the chain) — but `build_prompt` still uses `ChatPromptTemplate` and `HumanMessage`, so keep those. Remove `RunnableLambda`, `RunnablePassthrough`, `StrOutputParser` imports.
- **VALIDATE**: `cd backend && uv run python -c "from app.rag.pipeline import query_rag; import asyncio; print('Pipeline function imported successfully')"`
- **PERFORMANCE GAIN**: Eliminates one full vector search (~3-5ms in Qdrant), one embedding call, and the entire LCEL chain overhead per chat query.

---

### TASK 18: FIX filename collision in `documents.py`

**UPDATE** `backend/app/api/documents.py`

- **IMPLEMENT** (line 107): Change from:

  ```python
  file_path = f"{upload_dir}/{file.filename}"
  ```

  To:

  ```python
  import uuid
  safe_filename = f"{uuid.uuid4().hex}_{file.filename}"
  file_path = f"{upload_dir}/{safe_filename}"
  ```

  Also update the stored `file_path` in the Document creation (line 113) — it already uses `file_path` variable.

- **GOTCHA**: The `file_path` is used later for re-ingestion (`reprocess_document` reads `doc.file_path`). The UUID prefix ensures uniqueness. The original filename is preserved in `doc.filename` for display.
- **VALIDATE**: Check that `uuid` is already imported at line 4 (`import uuid`). Visual inspection.

---

### TASK 19: REPLACE raw status strings with `DocumentStatus` enum

**UPDATE** `backend/app/api/documents.py`

- **IMPLEMENT**: Add import: `from app.db.models.document import DocumentStatus`
- **Replace all raw status string literals**:

| Line(s) | Current                      | Replace With                                    |
| ------- | ---------------------------- | ----------------------------------------------- |
| 37      | `doc.status = "processing"`  | `doc.status = DocumentStatus.PROCESSING.value`  |
| 59      | `doc.status = "ready"`       | `doc.status = DocumentStatus.READY.value`       |
| 66      | `doc.status = "failed"`      | `doc.status = DocumentStatus.FAILED.value`      |
| 114     | `status="uploaded"`          | `status=DocumentStatus.UPLOADED.value`          |
| 161     | `doc.status == "processing"` | `doc.status == DocumentStatus.PROCESSING.value` |
| 185     | `doc.status == "processing"` | `doc.status == DocumentStatus.PROCESSING.value` |
| 195     | `doc.status = "pending"`     | `doc.status = DocumentStatus.PENDING.value`     |

- **VALIDATE**: `cd backend && uv run python -c "from app.api.documents import router; print('routes:', len(router.routes))"` — should show 4 routes (upload, list, delete, reprocess).

---

### TASK 20: EXTRACT shared helpers in `documents.py`

**UPDATE** `backend/app/api/documents.py`

- **IMPLEMENT**: Add helper functions before `process_document`:

```python
def get_document_or_404(db: Session, doc_id: str) -> Document:
    doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


def check_not_processing(doc: Document):
    if doc.status == DocumentStatus.PROCESSING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot perform this action while the document is being processed",
        )


def delete_document_vectors_safe(document_id: str):
    try:
        delete_document_vectors(document_id=document_id)
    except Exception:
        logger.exception("Failed to delete vectors for document %s", document_id)
```

- **IMPLEMENT**: Refactor `delete_document` (line 156) to use helpers:

  ```python
  @router.delete("/{doc_id}")
  async def delete_document(doc_id: str, db: DbSession, _: CurrentAdmin):
      doc = get_document_or_404(db, doc_id)
      check_not_processing(doc)
      delete_document_vectors_safe(document_id=doc_id)
      db.delete(doc)
      db.commit()
      return {"message": "Document and associated data deleted successfully."}
  ```

- **IMPLEMENT**: Refactor `reprocess_document` (line 174) to use helpers:

  ```python
  @router.post("/reprocess/{doc_id}", status_code=status.HTTP_202_ACCEPTED)
  async def reprocess_document(doc_id: str, background_tasks: BackgroundTasks, db: DbSession, _: CurrentAdmin):
      doc = get_document_or_404(db, doc_id)
      check_not_processing(doc)
      if not os.path.exists(doc.file_path):
          raise HTTPException(status_code=400, detail="Original file not found on disk")
      delete_document_vectors_safe(document_id=doc_id)
      doc.status = DocumentStatus.PENDING.value
      doc.chunk_count = None
      db.commit()
      background_tasks.add_task(process_document, doc_id, doc.file_path, doc.filename)
      return {"id": doc_id, "filename": doc.filename, "status": "reprocessing", "message": "Document re-ingestion started."}
  ```

- **GOTCHA**: Need `from sqlalchemy.orm import Session` at top of file (currently only `sessionmaker` is imported). Add `Session` to the import.

---

### TASK 21: FIX `admin.py` — Single GROUP BY query, logging, remove placeholder

**UPDATE** `backend/app/api/admin.py`

- **IMPLEMENT 1**: Replace 4× `SELECT COUNT(*)` with single GROUP BY query:

```python
@router.get("/stats")
async def get_stats(db: DbSession, _: CurrentAdmin):
    from sqlalchemy import func
    from app.db.models.document import DocumentStatus

    counts = (
        db.query(Document.status, func.count(Document.id))
        .group_by(Document.status)
        .all()
    )
    count_map = {status: count for status, count in counts}

    total = sum(count_map.values())
    ready = count_map.get(DocumentStatus.READY.value, 0)
    failed = count_map.get(DocumentStatus.FAILED.value, 0)
    processing = count_map.get(DocumentStatus.PROCESSING.value, 0)
```

- **IMPLEMENT 2**: Replace silent `except Exception: pass` with logging:

```python
    try:
        client = get_vectorstore_client()
        collection_info = client.get_collection("multi_modal_rag")
        total_chunks = collection_info.points_count
    except Exception:
        logger.warning("Could not fetch vector store stats")
```

- **IMPLEMENT 3**: Remove the `"total_queries": 0` from return dict (line 30), or make it meaningful by counting from a real source. If no source exists yet, keep as `0` but add a comment `# TODO: implement query tracking`.

- **IMPORTS**: Add `import logging` and `logger = logging.getLogger(__name__)` at top.

- **VALIDATE**: `cd backend && uv run python -c "from app.api.admin import router; print('routes:', len(router.routes))"` — should show 1 route (stats).

---

### TASK 22: UNIFY chat endpoints — extract shared handler

**UPDATE** `backend/app/api/chat.py`

- **IMPLEMENT**: Extract the shared response building into a helper, eliminating duplication between `/api/chat` and `/api/admin/chat`:

```python
async def handle_chat_query(request: ChatRequest) -> dict:
    result = await query_rag(request.query)
    return {
        "response": result["response"],
        "session_id": request.session_id,
        "sources": result.get("sources", []),
    }


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    return await handle_chat_query(request)


@router.post("/api/admin/chat", response_model=ChatResponse)
async def admin_chat(request: ChatRequest, _: CurrentAdmin):
    return await handle_chat_query(request)
```

- **GOTCHA**: The `from app.core.deps import CurrentAdmin` is currently a late import at line 30 (with `# noqa: E402`). Move it to the top of the file. The circular import risk is minimal since `deps.py` only imports from `core.security.py`, not from `api/chat.py`.
- **VALIDATE**: `cd backend && uv run python -c "from app.api.chat import router; print('routes:', len(router.routes))"` — should show 2 routes.

---

### TASK 23: CREATE `conftest.py` — Centralized test configuration

**CREATE** `backend/tests/conftest.py`

- **IMPLEMENT**:

```python
import os

# Must be set before any app imports
os.environ.setdefault("JWT_SECRET_KEY", "test_secret_key_32_chars_minimum_12345678")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG")
os.environ.setdefault("POSTGRES_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("QDRANT_URL", "http://localhost:6333")
os.environ.setdefault("MAX_FILE_SIZE_MB", "1")

import pytest
from app.core.config import get_settings


@pytest.fixture(autouse=True)
def clear_settings_cache():
    """Clear settings cache before each test to ensure fresh env vars."""
    get_settings.cache_clear()
    yield
```

- **RATIONALE**: `autouse=True` ensures `get_settings.cache_clear()` runs before every test, replacing the manual calls in each test file.
- **GOTCHA**: env vars must be set at module level (before any `from app.main import app`), and `conftest.py` executes at module level too. The `os.environ.setdefault` calls ensure env is clean but doesn't override explicit test overrides.
- **VALIDATE**: `cd backend && uv run python -c "from tests.conftest import *; print('conftest OK')"` — the import will execute the env setup.

---

### TASK 24: FIX `test_documents.py` — Remove 50MB allocation

**UPDATE** `backend/tests/test_documents.py`

- **IMPLEMENT**: The `conftest.py` already sets `MAX_FILE_SIZE_MB=1` (line in Task 23). So change `test_upload_file_too_large`:

```python
def test_upload_file_too_large():
    import os
    max_size_mb = int(os.environ.get("MAX_FILE_SIZE_MB", "1"))
    large_content = b"x" * ((max_size_mb * 1024 * 1024) + 1)
    response = client.post("/api/documents/upload", files={"file": ("large.pdf", large_content, "application/pdf")}, headers=headers)
    assert response.status_code == 413
```

- **RATIONALE**: `conftest.py` sets `MAX_FILE_SIZE_MB=1`, so the test payload is ~1MB instead of 50MB.
- **VALIDATE**: After all changes, run `cd backend && uv run pytest tests/test_documents.py -v` (requires running PostgreSQL infra).

---

### TASK 25: FIX `test_ingestion.py` — Narrow bare Exception

**UPDATE** `backend/tests/test_ingestion.py`

- **IMPLEMENT**: Change line 13 from `with pytest.raises(Exception):` → `with pytest.raises(FileNotFoundError):`. The function `ingest_document` calls `Path(file_path)` and then `open()` internally via unstructured, which should raise `FileNotFoundError` for a nonexistent path.
- **VALIDATE**: `cd backend && uv run pytest tests/test_ingestion.py -v` — test should still pass.

---

### TASK 26: REMOVE env boilerplate from all test files

**UPDATE** each of the 6 test files to remove env setup (now handled by `conftest.py`):

1. **`backend/tests/test_api.py`**: Remove lines 1-10 entirely (the `os.environ` block, `get_settings.cache_clear()`)
2. **`backend/tests/test_auth.py`**: Remove lines 1-8 (env block + cache_clear)
3. **`backend/tests/test_documents.py`**: Remove lines 1-8 (env block + cache_clear)
4. **`backend/tests/test_security.py`**: Remove lines 14-21 in `test_create_and_decode_token` and lines 33-39 in `test_decode_invalid_token` (the env blocks inside each test function — they override env per-test)
5. **`backend/tests/test_config.py`**: Remove line 1, 4 (`os.environ` import useless now, `get_settings.cache_clear()` handled by conftest)
6. **`backend/tests/test_ingestion.py`**: No changes needed (already has no env boilerplate)

- **GOTCHA**: `test_security.py` is unique — it sets env vars INSIDE individual test functions (not at module level). This is because it's a unit test that doesn't import `app`. Keep the env setup ONLY if it tests JWT token creation (which needs `JWT_SECRET_KEY`). The `conftest.py` already sets defaults via `setdefault`, so the test-level overrides may be unnecessary. Remove test-level env setting and verify tests pass.

- **GOTCHA**: `test_config.py` imports `get_settings` at line 2. The conftest clears `get_settings.cache_clear()` before each test via the autouse fixture. However, the module-level `get_settings.cache_clear()` at line 4 runs at import time (before conftest fixtures). Remove line 4. The conftest's fixture handles it before each test.

- **VALIDATE**: `cd backend && uv run pytest tests/test_security.py tests/test_config.py tests/test_api.py -v` — all should pass without env-related errors.

---

### TASK 27: IMPLEMENT DB-backed auth in `security.py`

**UPDATE** `backend/app/core/security.py`

This is the security fix. Currently `get_current_admin` (lines 43-50) only decodes a JWT token and returns the `"sub"` claim. It performs zero authorization checks — no DB lookup, no user validation, no `is_active` check.

- **IMPLEMENT**: Rewrite `get_current_admin` to look up the User in PostgreSQL:

```python
async def get_current_admin(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception

    from app.db.session import SessionLocal
    from app.db.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_id).first()
        if not user or not user.is_active:
            raise credentials_exception
        return {"user_id": user_id, "username": user.username}
    finally:
        db.close()
```

- **RATIONALE**: This makes the `User` model meaningful. The `is_active` column is now actually checked. Login must create a User record in the database (or we seed it on startup).
- **GOTCHA**: The current login flow (`auth.py`) bypasses the DB entirely — it just checks `ADMIN_PASSWORD_HASH` from env vars. We need to ensure there's a User record for the admin. Two approaches:
  - **Approach A (Recommended)**: In the `lifespan` in `main.py`, seed the admin user from environment variables if no user exists. This is the cleanest approach.
  - **Approach B**: In `auth.py`, after verifying password against env hash, `get_or_create` the user in the DB.

  **We'll use Approach A**: Update `backend/app/main.py` lifespan:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    _seed_admin_user()
    yield


def _seed_admin_user():
    from app.core.config import get_settings
    from app.db.session import SessionLocal
    from app.db.models.user import User

    settings = get_settings()
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()
        if not existing:
            from app.core.security import hash_password
            # The ADMIN_PASSWORD_HASH is already a bcrypt hash. Use it directly
            # rather than re-hashing. The env stores the hash, not the raw password.
            user = User(
                username=settings.ADMIN_USERNAME,
                password_hash=settings.ADMIN_PASSWORD_HASH,
                is_active=True,
            )
            db.add(user)
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()
```

- **UPDATE** `backend/app/main.py`: Add import `from app.db.models import create_tables` already exists. Add the `_seed_admin_user` function and call it from lifespan after `create_tables()`.

- **UPDATE** `backend/app/api/auth.py`: Currently, login uses env-var-based hardcoded check. Update to also check the DB. But since we seed the admin user in lifespan, and the username/password_hash matches env vars, the existing login flow still works. However, for consistency, update login to authenticate against DB:

```python
@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    settings = get_settings()

    from app.db.session import SessionLocal
    from app.db.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == form_data.username).first()
        if not user or not verify_password(form_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is disabled",
            )

        access_token = create_access_token(data={"sub": user.username})
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }
    finally:
        db.close()
```

- **GOTCHA**: This is a significant behavioral change. Before: auth uses env var hash only, no DB needed. After: auth requires DB and User table. Tests that don't have database access will fail. The `test_auth.py` tests need a real or mock DB. For now, test_auth.py needs to set up a User record or be skipped when no DB is available.

- **GOTCHA**: Remove `from app.core.config import get_settings` import in `auth.py` if it's no longer needed at the top (it's still needed for `settings.ACCESS_TOKEN_EXPIRE_MINUTES`). Keep it.

---

### TASK 28: UPDATE `auth.py` — Use configurable ADMIN_USERNAME

**UPDATE** `backend/app/api/auth.py`

- **IMPLEMENT**: Import `get_settings` is already at line 3. The login now uses DB (Task 27), so the hardcoded `admin_username = "admin"` at line 12 is removed.
- **VALIDATE**: Ensure the login endpoint works end-to-end with the seeded user. Test after Task 27 implementation.

---

## TESTING STRATEGY

### Unit Tests

- All unit tests in `tests/` must pass after changes
- The `test_security.py` tests must work with the new DB-backed auth (they may need fixture updates)
- The `test_ingestion.py` tests validate ingestion logic
- The `test_config.py` tests validate settings defaults

### Integration Tests

- Requires running PostgreSQL + Qdrant (via `make infra`)
- Test full upload → ingest → query cycle
- Test auth login → token usage → protected endpoint access
- Test document CRUD operations

### Edge Cases

- **Empty collections**: Chat query with no documents indexed
- **Invalid tokens**: Expired, malformed, wrong signature
- **File name collisions**: Uploading two files with same name
- **DB connection failure**: Auth and chat should degrade gracefully
- **Missing env vars**: App startup should still work with defaults
- **Large documents**: >10MB file upload validation
- **Non-existent document**: Delete/reprocess with bad doc_id

### Testing Commands

```bash
# Run all unit tests (those without infra dependency)
cd backend && uv run pytest tests/test_config.py tests/test_security.py tests/test_ingestion.py -v

# Run tests requiring infra
cd backend && uv run pytest tests/ -v
```

---

## VALIDATION COMMANDS

### Level 1: Syntax & Style

```bash
# Check all Python files parse correctly
cd backend && uv run python -c "
import py_compile, os
for root, dirs, files in os.walk('app'):
    for f in files:
        if f.endswith('.py'):
            py_compile.compile(os.path.join(root, f), doraise=True)
print('All files compile OK')
"

# Verify imports work
cd backend && uv run python -c "from app.main import app; print('App imports OK')"

# Verify all route count is correct
cd backend && uv run python -c "
from app.api import auth, documents, chat, admin
print('Auth routes:', len(auth.router.routes))
print('Doc routes:', len(documents.router.routes))
print('Chat routes:', len(chat.router.routes))
print('Admin routes:', len(admin.router.routes))
"
```

### Level 2: Unit Tests (no infra required)

```bash
cd backend && uv run pytest tests/test_config.py tests/test_security.py tests/test_ingestion.py -v
```

### Level 3: All Tests (requires infra — `make infra`)

```bash
cd backend && uv run pytest tests/ -v
```

### Level 4: Docker Build Validation

```bash
# Build production image
docker build -t quaestio-backend:test -f backend/Dockerfile backend/

# Verify container starts
docker run --rm quaestio-backend:test uv run python -c "from app.main import app; print('Container OK')"
```

### Level 5: Manual Validation (API)

```bash
# Start backend locally after infra is up
cd backend && uv run uvicorn app.main:app --reload --port 8000

# Test health
curl http://localhost:8000/health

# Test login
curl -X POST http://localhost:8000/api/auth/login -d "username=admin&password=test_password"

# Test protected endpoint
curl http://localhost:8000/api/documents/ -H "Authorization: Bearer $(curl -s -X POST http://localhost:8000/api/auth/login -d 'username=admin&password=test_password' | python -c 'import sys,json;print(json.load(sys.stdin)[\"access_token\"])')"
```

---

## ACCEPTANCE CRITERIA

- [ ] All 29 tasks completed in order
- [ ] Each task validation passed immediately after implementation
- [ ] `cd backend && uv run python -c "from app.main import app"` succeeds with no ImportError
- [ ] All Level 1 syntax/style validations pass
- [ ] All Level 2 unit tests pass (test_config, test_security, test_ingestion)
- [ ] All Level 3 integration tests pass (requires infra)
- [ ] Docker build succeeds with no errors
- [ ] Docker image is smaller (dev deps removed, -ind language pack removed, gcc removed)
- [ ] Chat endpoint makes exactly 1 Qdrant query per request (not 2)
- [ ] Auth endpoint checks User DB table and `is_active` flag
- [ ] No `datetime.utcnow` usage remains (replaced with `datetime.now(timezone.utc)`)
- [ ] No `os.environ` boilerplate in test files (all in conftest.py)
- [ ] `SqlByteStore.mset` fires at most 2 SQL queries per call (1 SELECT + 1 batch UPDATE/INSERT)
- [ ] All raw status strings replaced with `DocumentStatus` enum references
- [ ] `EMBEDDING_DIMENSION` configurable from env or defaults to 384
- [ ] Filename collisions prevented via UUID prefix

---

## COMPLETION CHECKLIST

- [ ] Task 1: UPDATE config.py — Add EMBEDDING_DIMENSION, ADMIN_USERNAME
- [ ] Task 2: UPDATE backend/.env.example — Document new settings
- [ ] Task 3: CREATE DocumentStatus enum in document.py
- [ ] Task 4: UPDATE document.py — chunk_count→Integer, metadata_json→JSONB, utcnow fix
- [ ] Task 5: UPDATE user.py — utcnow fix
- [ ] Task 6: UPDATE docstore.py — utcnow fix
- [ ] Task 7: REMOVE unused imports (models.py, chat.py, pipeline.py, ingestion.py)
- [ ] Task 8: CREATE .dockerignore
- [ ] Task 9: UPDATE pyproject.toml — Prune dependencies
- [ ] Task 10: UPDATE Dockerfile — Production hardening
- [ ] Task 11: UPDATE docker-compose.yml — Fix env and volume issues
- [ ] Task 12: REMOVE duplicate get_db from session.py
- [ ] Task 13: FIX SqlByteStore.mset — Eliminate N+1 query
- [ ] Task 14: FIX SqlByteStore.yield_keys — Stream via yield_per
- [ ] Task 15: CACHE retriever, vectorstore, LLM, embeddings
- [ ] Task 16: FIX hardcoded vector dimension in retriever.py
- [ ] Task 17: ELIMINATE duplicate Qdrant query in pipeline.py
- [ ] Task 18: FIX filename collision in documents.py
- [ ] Task 19: REPLACE raw status strings with DocumentStatus enum
- [ ] Task 20: EXTRACT shared helpers in documents.py
- [ ] Task 21: FIX admin.py — GROUP BY, logging, remove placeholder
- [ ] Task 22: UNIFY chat endpoints — extract shared handler
- [ ] Task 23: CREATE conftest.py
- [ ] Task 24: FIX test_documents.py — Remove 50MB allocation
- [ ] Task 25: FIX test_ingestion.py — Narrow bare Exception
- [ ] Task 26: REMOVE env boilerplate from all 6 test files
- [ ] Task 27: IMPLEMENT DB-backed auth in security.py
- [ ] Task 28: UPDATE auth.py — Use configurable ADMIN_USERNAME
- [ ] All validation commands pass

---

## NOTES

### Design Decisions

1. **Vector dimension hardcoded as 384**: Rather than making the dimension auto-detected from the embedding model (which would require an inference call on every startup, adding complexity and a startup dependency on Ollama), we make it configurable via `Settings.EMBEDDING_DIMENSION`. The user must ensure this matches the embedding model's output dimension. For `qwen3-embedding:0.6b` it's 384.

2. **DB-backed auth approach**: We seed the admin user from env vars on app startup (in `lifespan`), then authenticate against the DB. This keeps the simple env-var-based configuration while making auth actually go through the DB. The `is_active` column is now meaningful.

3. **Caching strategy**: `lru_cache` is used rather than manual singletons because it's Pythonic, thread-safe for our use case, and automatically handles cache invalidation if we ever need to change parameters. The Qdrant client is connection-pooled internally, so caching is safe.

4. **Pipeline refactor**: Removing the LCEL chain in favor of direct calls is a tradeoff — we lose the compositional chain abstraction but gain one fewer Qdrant query and simpler debugging. For this codebase's size, the direct approach is clearer and faster.

### SQLAlchemy Model Changes

The `chunk_count` field changes from `String(50)` to `Integer`. This requires either:

- A migration (using Alembic or raw SQL)
- Dropping and recreating the table (acceptable for MVP, no production data)

Since there's no Alembic setup yet, the plan recommends just updating the model definition. If the table already exists with `String(50)`, the new `Integer` column type will be applied on next `create_tables()` call only for new tables. For existing deployments, you'd need to either migrate manually or drop/recreate.

### Dependency Changes

- `langchain-community`: Removed — not imported anywhere in `app/`. If any transitive dependency fails, add back.
- `langchain-postgres`: Removed — we use custom `SqlByteStore` instead of `PostgresByteStore`.
- `langchain-unstructured`: Removed — we use `unstructured` directly.
- `unstructured[all-docs]` → `unstructured[pdf,docx,md]`: Reduces transitive dependencies significantly.
- `langchain-classic`: Added as explicit dependency — it's currently pulled transitively but should be explicit.

### Confidence Score

**8/10** — The plan addresses all critical and high-severity issues. Most changes are isolated and well-understood. The main risks are:

- The SqlByteStore `mset` refactor (Task 13) could have edge cases if the bytes store encoding differs
- The DB-backed auth (Task 27) changes authentication behavior — must be tested thoroughly
- The pipeline refactor (Task 17) changes the core query flow — verify response format remains identical
- Python 3.14 requirement might not have the `langchain_classic` package available. If not, pin to Python 3.13 or find an alternative.
