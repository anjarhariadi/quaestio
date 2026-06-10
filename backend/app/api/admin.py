from fastapi import APIRouter
from app.core.deps import CurrentAdmin, DbSession
from app.db.models.document import Document
from app.rag.retriever import get_vectorstore_client

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats")
async def get_stats(db: DbSession, _: CurrentAdmin):
    total = db.query(Document).count()
    ready = db.query(Document).filter(Document.status == "ready").count()
    failed = db.query(Document).filter(Document.status == "failed").count()
    processing = db.query(Document).filter(Document.status == "processing").count()

    total_chunks = 0
    try:
        client = get_vectorstore_client()
        collection_info = client.get_collection("multi_modal_rag")
        total_chunks = collection_info.points_count
    except Exception:
        pass

    return {
        "total_documents": total,
        "ready_documents": ready,
        "failed_documents": failed,
        "processing_documents": processing,
        "total_chunks": total_chunks,
        "total_queries": 0,
    }
