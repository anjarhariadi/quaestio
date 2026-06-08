from typing import Annotated, Dict, Any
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

from app.core.security import get_current_admin  # noqa: E402
CurrentAdmin = Annotated[Dict[str, Any], Depends(get_current_admin)]
