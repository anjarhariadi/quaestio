from typing import List, Tuple, Iterator, Optional
from langchain_core.stores import ByteStore
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.models.docstore import DocStoreEntry


class SqlByteStore(ByteStore):
    def __init__(self, collection_name: str = "docstore"):
        self.collection = collection_name

    def _get_session(self) -> Session:
        return SessionLocal()

    def mget(self, keys: List[str]) -> List[Optional[bytes]]:
        session = self._get_session()
        try:
            entries = session.query(DocStoreEntry).filter(
                DocStoreEntry.key.in_(keys),
                DocStoreEntry.collection == self.collection,
            ).all()
            lookup = {e.key: e.value for e in entries}
            return [lookup.get(k) for k in keys]
        finally:
            session.close()

    def mset(self, key_value_pairs: List[Tuple[str, bytes]]):
        session = self._get_session()
        try:
            for key, value in key_value_pairs:
                entry = session.query(DocStoreEntry).filter(
                    DocStoreEntry.key == key,
                    DocStoreEntry.collection == self.collection,
                ).first()
                if entry:
                    entry.value = value
                else:
                    entry = DocStoreEntry(
                        key=key,
                        value=value,
                        collection=self.collection,
                    )
                    session.add(entry)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def mdelete(self, keys: List[str]):
        session = self._get_session()
        try:
            session.query(DocStoreEntry).filter(
                DocStoreEntry.key.in_(keys),
                DocStoreEntry.collection == self.collection,
            ).delete(synchronize_session=False)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def yield_keys(self, *, prefix: Optional[str] = None) -> Iterator[str]:
        session = self._get_session()
        try:
            query = session.query(DocStoreEntry.key).filter(
                DocStoreEntry.collection == self.collection,
            )
            if prefix:
                query = query.filter(DocStoreEntry.key.startswith(prefix))
            for (key,) in query.all():
                yield key
        finally:
            session.close()
