# Quaestio — Enterprise Multimodal RAG System

**Local-first, privacy-preserving knowledge management.** Quaestio ingests multimodal documents (PDF, DOCX, MD, TXT), indexes them via a local RAG pipeline, and surfaces answers through a natural language chat interface — all running on your own infrastructure with zero external API calls.

## Features

- **Multimodal ingestion** — extracts text, tables (HTML), and images (base64) from documents
- **Local LLM inference** — uses Ollama (`llama3.2`, `llava`, `qwen3-embedding`) — no data leaves your machine
- **Multi-Vector Retrieval** — summaries stored in Qdrant for fast search, originals in PostgreSQL for accurate answers
- **Admin dashboard** — upload, manage, reprocess documents, monitor stats
- **Chat interface** — public query endpoint + admin chat with source attribution
- **Docker orchestration** — run full stack with a single `docker compose up`

## Architecture

```
┌─────────────────────────────────────────┐
│         Frontend-Admin (React)          │
│  Login | Dashboard | Documents | Chat   │
└──────────────────┬──────────────────────┘
                   │ REST API + JWT
┌──────────────────┴──────────────────────┐
│            Backend (FastAPI)            │
│  ┌──────────────────────────────────┐   │
│  │          RAG Pipeline            │   │
│  │  Ingest → Summarise → Embed →    │   │
│  │             Retrieve → Generate  │   │
│  └──────────────────────────────────┘   │
│  Auth | Documents | Chat | Admin Stats  │
└───────────┬──────────────┬──────────────┘
            │              │
     ┌──────┴──────┐  ┌────┴────────┐
     │   Qdrant    │  │  PostgreSQL │
     │  (vectors)  │  │  (rels +    │
     │             │  │   docstore) │
     └─────────────┘  └─────────────┘
     ┌─────────────┐
     │   Ollama    │
     │  (LLMs +    │
     │  embeddings)│
     └─────────────┘
```

## Tech Stack

| Layer                 | Technology                                           |
| --------------------- | ---------------------------------------------------- |
| **Backend**           | Python 3.14, FastAPI, LangChain, SQLAlchemy          |
| **Frontend**          | React 19, TypeScript 6, Vite 8, Tailwind CSS 4       |
| **Vector Store**      | Qdrant                                               |
| **Relational DB**     | PostgreSQL 16                                        |
| **LLM / Embeddings**  | Ollama (llama3.2:3b, llava:7b, qwen3-embedding:0.6b) |
| **Document Parsing**  | Unstructured (PDF, DOCX, MD, TXT)                    |
| **Auth**              | JWT (PyJWT + bcrypt)                                 |
| **Container Runtime** | Podman or Docker                                     |

## Prerequisites

- **Container engine** — [Podman](https://podman.io/) or [Docker](https://docker.com/)
- **Python** ≥ 3.14 with [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- **Node.js** ≥ 24 with npm (included)
- **Ollama** running locally (install from [ollama.com](https://ollama.com/)) with models:
  ```bash
  ollama pull llama3.2:3b
  ollama pull llava:7b
  ollama pull qwen3-embedding:0.6b
  ```

## Quick Start

```bash
# 1. Full setup (env → containers → deps → db tables)
make setup

# 2. Run backend (terminal 1)
make backend-dev

# 3. Run frontend (terminal 2)
make frontend-dev
```

Open **http://localhost:3000** and log in with the default admin credentials (configured in `.env`).

### Makefile reference

```
make help              Show all targets
make setup             Full project setup
make env               Create .env from template
make infra             Start PostgreSQL + Qdrant containers
make infra-pull        Pull container images
make infra-stop        Stop containers
make infra-clean       Remove containers + volumes (destructive)
make db-init           Create database tables
make db-reset          Reset database
make backend-install   uv sync
make backend-dev       Run backend (uvicorn --reload)
make frontend-install  npm install
make frontend-dev      Run frontend (vite dev)
make test              Run pytest
```

The Makefile automatically detects Podman or Docker. Override with:

```bash
make ENGINE=docker <target>
```

## Development

### Environment variables

Copy `.env.example → .env` (done automatically by `make env`):

```bash
# Must be configured before first login
ADMIN_PASSWORD_HASH=<bcrypt hash of your admin password>
JWT_SECRET_KEY=<32+ character random string>
```

Generate a password hash:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'your-password', bcrypt.gensalt()).decode())"
```

### Project structure

```
quaestio/
├── backend/
│   ├── app/
│   │   ├── api/           # Route handlers (auth, documents, chat, admin)
│   │   ├── core/          # Config, JWT, dependency injection
│   │   ├── db/            # SQLAlchemy models + SqlByteStore docstore
│   │   └── rag/           # RAG pipeline (ingestion, summarizer, retriever, embeddings, LLM)
│   ├── tests/             # Pytest test suite
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend-admin/
│   ├── src/
│   │   ├── features/      # Feature modules (auth, dashboard, documents, chat)
│   │   ├── components/    # Shared + shadcn/ui components
│   │   ├── pages/         # Route-level pages
│   │   └── lib/           # Axios API client with JWT interceptor
│   └── package.json
├── docker-compose.yml     # Production-style Docker orchestration
├── Makefile               # Development workflow automation
└── PRD.md                 # Full product requirements document
```

### Running tests

```bash
make test                  # pytest in backend/
```

## API Overview

| Method   | Path                            | Auth  | Description                  |
| -------- | ------------------------------- | ----- | ---------------------------- |
| `GET`    | `/health`                       | No    | Health check                 |
| `POST`   | `/api/auth/login`               | No    | Admin login (JWT)            |
| `POST`   | `/api/documents/upload`         | Admin | Upload document              |
| `GET`    | `/api/documents/`               | Admin | List documents               |
| `DELETE` | `/api/documents/{id}`           | Admin | Delete document              |
| `POST`   | `/api/documents/reprocess/{id}` | Admin | Re-ingest document           |
| `POST`   | `/api/chat`                     | No    | Public chat query            |
| `POST`   | `/api/admin/chat`               | Admin | Chat with source attribution |
| `GET`    | `/api/admin/stats`              | Admin | Dashboard statistics         |

Full API spec at `http://localhost:8000/docs` (Swagger UI) when the backend is running.

## Deployment

```bash
docker compose up -d
```

This starts PostgreSQL, Qdrant, and the backend. Ollama must be running separately on the host or added to `docker-compose.yml`.
