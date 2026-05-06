from fastapi import APIRouter, Depends
from app.core.deps import CurrentAdmin, DbSession
from app.db.models.document import Document

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats")
async def get_stats(db: DbSession, _: CurrentAdmin):
    total = db.query(Document).count()
    ready = db.query(Document).filter(Document.status == "ready").count()
    failed = db.query(Document).filter(Document.status == "failed").count()
    processing = db.query(Document).filter(Document.status == "processing").count()

    from app.rag.retriever import init_retriever
    retriever = init_retriever()
    chunk_count = retriever.vectorstore.client.get_collection_info("multi_modal_rag").points_count

    return {
        "total_documents": total,
        "ready_documents": ready,
        "failed_documents": failed,
        "processing_documents": processing,
        "total_chunks": chunk_count,
    }
