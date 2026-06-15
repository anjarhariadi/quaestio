from sqlalchemy import Column, String, LargeBinary, DateTime
from app.db.models import Base
from datetime import datetime, timezone


class DocStoreEntry(Base):
    __tablename__ = "docstore"

    key = Column(String(255), primary_key=True)
    value = Column(LargeBinary, nullable=False)
    collection = Column(String(255), nullable=False, default="default")
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
