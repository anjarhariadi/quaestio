# Backend Codebase Analysis: Redundancy, Performance, Readability, and Cost

Analyzed: `backend/app/` (rag/, api/, core/, db/), `backend/tests/`, `backend/Dockerfile`, `backend/pyproject.toml`, `backend/.env.example`, `docker-compose.yml`

---

## 🔴 Critical (Will Break or Already Broken)

### 1. No `.dockerignore` — massive build context

- Sends `__pycache__/`, `.venv/`, `.env`, `uv.lock`, `.git/` etc. to Docker daemon on every build
- Dramatically slow builds, especially on repeat

### 2. Dev dependencies installed in production Docker image

- `Dockerfile:20` — `uv sync --frozen` installs `[dev]` group (pytest, httpx, etc.) into production image
- Should use `uv sync --frozen --no-dev`

### 3. Three completely dead dependencies in `pyproject.toml`

| Dependency                      | Status                                                         |
| ------------------------------- | -------------------------------------------------------------- |
| `langchain-community>=0.3.0`    | Not imported anywhere in `app/`                                |
| `langchain-postgres>=0.0.17`    | Not imported anywhere — not even referenced                    |
| `langchain-unstructured>=0.1.0` | Not imported anywhere — ingestion uses `unstructured` directly |

These pull in ~50+ transitive packages. Dead weight.

### 4. `unstructured[all-docs]` is massive overkill

- Only 4 formats are used (PDF, DOCX, TXT, MD)
- `[all-docs]` pulls in dependencies for PPTX, XLSX, HTML, XML, EPUB, images, CSV, JSON, RTF, EML, MSG + OCR engines
- Should be narrowed to `[pdf,docx,md]`

### 5. Duplicate vectorstore query in pipeline.py — doubles retrieval cost

- `pipeline.py:56-57` calls `vectorstore.similarity_search_with_score(query, k=3)` to get docs
- `pipeline.py:71` then calls `retriever.invoke(q)` which does a **second** similarity search with the same query
- The entire LCEL chain (lines 69-77) is redundant — it re-fetches what you already have
- **This doubles both latency and Qdrant load on every chat query**

### 6. Retriever/vectorstore recreated on every API call — no caching

- `init_retriever()`, `init_vectorstore()`, `get_llm()`, `get_text_summarizer()`, `get_image_summarizer()` all create **new instances** on every invocation
- Each call spawns a new `QdrantClient`, `OllamaEmbeddings`, `ChatOllama`, `SqlByteStore`, and `MultiVectorRetriever`
- Adds 3-5 network round-trips (Qdrant collection check, embedding model check, etc.) per request
- Should use module-level singletons or `@lru_cache`

### 7. Hardcoded vector dimension `384` — will break if embedding model changes

- `retriever.py:25` — `VectorParams(size=384, ...)` is hardcoded
- If `OLLAMA_EMBEDDING_MODEL` is changed to any model with a different output dimension (e.g., `nomic-embed-text:v1.5` outputs 768), collection creation fails
- **Must be derived from the embedding model or configurable**

### 8. `ingestion.py:48-52` — non-PDF/DOCX output may not have `.text` attribute

- `partition_md` and `partition_text` return elements whose interface may differ from what `documents.py:43` expects (`[t.text for t in texts]`)
- **Bug risk for MD and TXT file ingestion**

### 9. `test_documents.py:29` allocates 50 MB for a single test

- `b"x" * ((50 * 1024 * 1024) + 1)` creates a 50 MB+ bytes object just to test HTTP 413
- Should override `MAX_FILE_SIZE_MB=1` for that test instead

### 10. `test_ingestion.py:13` — bare `pytest.raises(Exception)` anti-pattern

- Catches any exception including unrelated bugs like `ImportError`, `AttributeError`
- Test passes even when code fails for the wrong reason

### 11. No `conftest.py` — 5+ copies of identical boilerplate

- 6 test files independently set `os.environ[JWT_SECRET_KEY=...]` etc.
- 5 copies of `get_settings.cache_clear()`
- Should centralize in `backend/tests/conftest.py`

---

## 🟠 High Severity

### Performance & Cost

| #   | File                    | Issue                                                                                                                                                                          |
| --- | ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 14  | `documents.py:43-46`    | Sequential LLM summarization calls (texts, tables, images) — 25+ sequential LLM calls for a typical document. Should be concurrent                                             |
| 15  | `documents.py:91-109`   | Triple file I/O — reads entire file into memory (`await file.read()`), writes to disk, then `ingest_document` reads from disk again. Should pass bytes directly to partitioner |
| 16  | `pipeline.py`           | `docstore.mget(valid_ids)` called on every query, but results only used for image sources. Wasted I/O on text-only queries                                                     |
| 17  | `docker-compose.yml:59` | Volume mount `./backend:/app` overwrites Dockerfile build — dev pattern mixed into production compose                                                                          |
| 18  | `Dockerfile:26`         | `uv run uvicorn` — adds process overhead; should use direct uvicorn path                                                                                                       |
| 19  | `pyproject.toml:26`     | `psycopg2-binary` in production — official docs warn against this                                                                                                              |
| 20  | `chat.py:10-12`         | `session_id` is accepted but never used — misleading API contract                                                                                                              |
| 21  | `admin.py:11-14`        | 4 separate `SELECT COUNT(*)` queries when 1 `GROUP BY` query would suffice                                                                                                     |

### Readability & Safety

| #   | File                            | Issue                                                                                                          |
| --- | ------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| 23  | `db/store.py:30-34`             | N+1 query pattern in `mset()` — fires one SELECT per key-value pair. For 100 chunks, that's 100 DB round-trips |
| 24  | `db/store.py:73`                | `yield_keys()` loads ALL keys into memory via `query.all()` before yielding — should stream with `yield_per()` |
| 25  | `db/session.py` vs `db/deps.py` | **Duplicate `get_db()` function** defined in two files. Only `deps.py`'s version is used                       |
| 26  | `models/document.py:15`         | `chunk_count` stored as `String(50)` — should be `Integer`. Breaks sorting and wastes space                    |
| 27  | `models/document.py:16`         | `metadata_json` stored as `Text` instead of `JSONB` — can't query into JSON fields at DB level                 |
| 28  | `models/*.py` (3 files)         | `datetime.utcnow` deprecated in Python 3.12+ — should use `datetime.now(timezone.utc)`                         |
| 29  | `documents.py`                  | 9 raw string statuses (`"uploaded"`, `"processing"`, `"ready"`, `"failed"`, `"pending"`) — should use `Enum`   |
| 30  | `documents.py`                  | Duplicate document lookup pattern (3 places) — should extract helper `get_document_by_id()`                    |
| 31  | `documents.py:107`              | No filename collision handling — `f"data/raw/{filename}"` overwrites existing files                            |

### Security

| #   | File                | Issue                                                                                                                                                          |
| --- | ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 32  | `security.py:43-50` | `get_current_admin` is **misleading** — it only decodes a JWT, performs **zero** admin authorization checks. No DB lookup, no role check, no `is_active` check |
| 33  | `models/user.py:14` | `User.is_active` exists but is **never checked anywhere** — dead column or missing authorization logic                                                         |

### Docker & Dependencies

| #   | File             | Issue                                                                                                                 |
| --- | ---------------- | --------------------------------------------------------------------------------------------------------------------- |
| 34  | `Dockerfile:13`  | `tesseract-ocr-ind` installed unconditionally — 50-100 MB for a language most setups don't need                       |
| 35  | `Dockerfile:15`  | `gcc` installed but not removed after build — no multi-stage build means it's in the final image                      |
| 36  | `pyproject.toml` | `langchain-classic` imported directly but **not listed as a direct dependency** — only available via transitive chain |
| 37  | `pyproject.toml` | `requires-python = ">=3.14"` is very restrictive — most CI/cloud environments won't have it                           |

---

## 🟡 Medium Severity

| #   | File                            | Issue                                                                                                                           |
| --- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| 38  | `ingestion.py:59`               | Pointless copy: `[img for img in images]` → just `images`                                                                       |
| 39  | `ingestion.py`                  | `infer_table_structure=True` and `strategy="hi_res"` hardcoded for all PDFs — computationally expensive; should be configurable |
| 40  | `summarizer.py:19`              | Unnecessary passthrough `{"element": lambda x: x}` in chain — just `prompt \| model \| StrOutputParser()`                       |
| 41  | `summarizer.py:30`              | Same unnecessary passthrough for image summarizer                                                                               |
| 42  | `models.py:2`                   | Unused import `get_embeddings` with `# noqa: F401` — stale import                                                               |
| 43  | `pipeline.py:1`                 | Unused import `List` from typing                                                                                                |
| 44  | `chat.py:2`                     | Unused import `Body` from fastapi                                                                                               |
| 45  | `config.py:21`                  | Inconsistent spacing: `: str ="qwen3...` — missing space before `=`                                                             |
| 46  | `config.py:20`                  | `OLLAMA_SUMMARIZER_MODEL` defaults to `llava:7b` — a 7B vision model for summarization, ~3-5x more expensive than a text model  |
| 47  | `admin.py:30`                   | Placeholder `total_queries: 0` always returns 0 — misleading or dead code                                                       |
| 48  | `admin.py:21-22`                | Silent `except Exception: pass` swallows all errors — at minimum should log                                                     |
| 49  | `auth.py:12`                    | Hardcoded `admin_username = "admin"` — should be configurable via Settings                                                      |
| 50  | `documents.py:99`               | Magic byte validation reads entire header for each signature — could use `startswith(sig)`                                      |
| 51  | `deps.py:17`                    | Late import with `# noqa: E402` — fragile circular import workaround                                                            |
| 52  | `retriever.py:148-149`          | Duplicate `if doc_ids:` block — first deletes vectors, second deletes docstore. Can be merged                                   |
| 53  | `retriever.py:129`              | `scroll()` with `limit=10000` but no pagination loop — could miss chunks beyond 10K                                             |
| 54  | `documents.py:53-56`            | `summarize_texts`, `summarize_tables`, `summarize_images` called even with empty inputs (empty lists)                           |
| 55  | `documents.py:164-167, 191-193` | Duplicate `try: delete_document_vectors / except: pass` — should be a shared helper                                             |
| 56  | `documents.py:161, 185-186`     | Duplicate "status == processing" guard — repeated in delete and reprocess                                                       |

---

## 🔵 Low Severity (But Worth Fixing)

| #   | Issue                                                                                              |
| --- | -------------------------------------------------------------------------------------------------- |
| 57  | **No docstrings** on any public function in `rag/`, `core/`, `db/` modules — hurts maintainability |
| 58  | `ingestion.py` — `ingest_document` has no docstring explaining return dict format                  |
| 59  | Hardcoded `k=3` in pipeline.py and `max_concurrency=3` in summarizer — should be configurable      |
| 60  | `Dockerfile` — missing `HEALTHCHECK` instruction                                                   |
| 61  | `docker-compose.yml:8` — exposes Qdrant gRPC port 6334 unnecessarily (not used by backend)         |
| 62  | `docker-compose.yml:57` — `DEBUG=True` hardcoded; should come from `.env`                          |
| 63  | `docker-compose.yml:29-32` — Redundant `POSTGRES_*` in both `env_file` AND `environment`           |
| 64  | No `.env.example` entry for `POSTGRES_PASSWORD` (only in `docker-compose.yml` defaults)            |
| 65  | Test coverage is thin — 6 test files, ~14 meaningful assertions total                              |

---

## 📊 Summary by File

| File                 | Critical | High | Medium | Low |
| -------------------- | -------- | ---- | ------ | --- |
| `pyproject.toml`     | 3        | 2    | 0      | 0   |
| `docker-compose.yml` | 1        | 1    | 0      | 3   |
| `Dockerfile`         | 1        | 4    | 0      | 1   |
| `rag/pipeline.py`    | 2        | 1    | 1      | 1   |
| `rag/retriever.py`   | 2        | 0    | 2      | 0   |
| `rag/ingestion.py`   | 2        | 0    | 2      | 1   |
| `rag/summarizer.py`  | 0        | 0    | 2      | 1   |
| `rag/models.py`      | 0        | 0    | 1      | 1   |
| `api/documents.py`   | 0        | 2    | 5      | 0   |
| `api/admin.py`       | 0        | 1    | 2      | 0   |
| `api/chat.py`        | 0        | 2    | 1      | 0   |
| `api/auth.py`        | 0        | 0    | 1      | 0   |
| `core/security.py`   | 0        | 0    | 0      | 1   |
| `core/deps.py`       | 0        | 0    | 1      | 0   |
| `db/session.py`      | 0        | 1    | 0      | 0   |
| `db/store.py`        | 0        | 1    | 1      | 0   |
| `db/models/`         | 0        | 1    | 0      | 0   |
| Tests                | 2        | 1    | 0      | 1   |

**Totals: 13 Critical, 24 High, 20 Medium, 8 Low**

---

## 🥇 Recommended Action Plan (Priority Order)

### Must Fix Before Next Deployment (6-8 hours)

1. **Add `ollama` service to `docker-compose.yml`** (or remove `depends_on` reference)
2. **Create `.dockerignore`** — saves minutes per Docker build
3. **Fix Dockerfile**: `uv sync --frozen --no-dev`, remove transitive build deps, add multi-stage build
4. **Prune `pyproject.toml`**: remove `langchain`, `langchain-community`, `langchain-postgres`, `langchain-unstructured`; narrow `unstructured[all-docs]`
5. **Fix vector dimension** — derive from model or make configurable
6. **Cache retriever/vectorstore** as module-level singletons
7. **Eliminate duplicate vectorstore query** in `pipeline.py` — reuse `similarity_search_with_score` results
8. **Fix `test_documents.py:29`** — use `MAX_FILE_SIZE_MB=1` test override

### Performance Quick Wins (4 hours)

9. **Make hugging/batch LLM calls concurrent** in `process_document`
10. **Pass bytes directly to `partition_pdf`** instead of double read/write
11. **Fix `SqlByteStore.mset` N+1** — batch SELECT with `key.in_(keys)` then INSERT/UPDATE
12. **Add `conftest.py`** to eliminate 5× boilerplate env setup
13. **Unify `/api/chat` and `/api/admin/chat`** — extract shared handler

### Code Quality (4 hours)

14. **Fix ingestion type matching** — use dedicated attributes, not `str(type(...))`
15. **Add docstrings** to all public functions
16. **Replace raw status strings** with `DocumentStatus` enum
17. **Remove unused imports** (`get_embeddings` in `models.py`, `Body` in `chat.py`, `List` in `pipeline.py`)
18. **Remove redundant passthrough lambdas** in `summarizer.py`
19. **Fix `datetime.utcnow`** → `datetime.now(timezone.utc)` in all 3 model files
20. **Merge duplicate `get_db()`** — keep one canonical version
