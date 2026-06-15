from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.db.models import create_tables
from app.api import auth, documents, chat, admin

settings = get_settings()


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


app = FastAPI(
    title="Quaestio RAG API",
    description="Enterprise Multimodal RAG System",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(admin.router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
