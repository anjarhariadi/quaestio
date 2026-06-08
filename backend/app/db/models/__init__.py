from sqlalchemy.orm import declarative_base

Base = declarative_base()

from app.db.models.document import Document  # noqa: F401
from app.db.models.user import User  # noqa: F401
from app.db.models.docstore import DocStoreEntry  # noqa: F401


def create_tables():
    from app.db.session import engine
    Base.metadata.create_all(bind=engine)
