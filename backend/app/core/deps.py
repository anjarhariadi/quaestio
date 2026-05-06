from typing import Annotated, Any, Dict
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.security import get_current_admin


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]

CurrentAdmin = Annotated[Dict[str, Any], Depends(get_current_admin)]
