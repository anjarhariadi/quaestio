import logging
from fastapi import APIRouter
from sqlalchemy import func
from app.core.deps import CurrentAdmin, DbSession
from app.db.models.document import Document, DocumentStatus
from app.rag.retriever import get_vectorstore_client

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats")
async def get_stats(db: DbSession, _: CurrentAdmin):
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

    total_chunks = 0
    try:
        client = get_vectorstore_client()
        collection_info = client.get_collection("multi_modal_rag")
        total_chunks = collection_info.points_count
    except Exception:
        logger.warning("Could not fetch vector store stats")

    return {
        "total_documents": total,
        "ready_documents": ready,
        "failed_documents": failed,
        "processing_documents": processing,
        "total_chunks": total_chunks,
        "total_queries": 0,
    }
