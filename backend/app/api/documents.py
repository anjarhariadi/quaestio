import json
import logging
import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Query, status
from sqlalchemy.orm import sessionmaker, Session
from app.core.deps import DbSession, CurrentAdmin
from app.core.config import get_settings
from app.db.models.document import Document, DocumentStatus
from app.db.session import engine
from app.rag.ingestion import ingest_document
from app.rag.summarizer import summarize_texts, summarize_tables, summarize_images
from app.rag.retriever import add_documents_to_retriever, delete_document_vectors

logger = logging.getLogger(__name__)

background_session_factory = sessionmaker(bind=engine)

router = APIRouter(prefix="/api/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt", ".md"}

MAGIC_BYTES = {
    ".pdf": [b"%PDF"],
    ".docx": [b"PK\x03\x04"],
    ".doc": [b"PK\x03\x04", b"\xD0\xCF\x11\xE0"],
    ".txt": None,
    ".md": None,
}


def get_document_or_404(db: Session, doc_id: str) -> Document:
    doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


def check_not_processing(doc: Document):
    if doc.status == DocumentStatus.PROCESSING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot perform this action while the document is being processed",
        )


def delete_document_vectors_safe(document_id: str):
    try:
        delete_document_vectors(document_id=document_id)
    except Exception:
        logger.exception("Failed to delete vectors for document %s", document_id)


def process_document(doc_id: str, file_path: str, filename: str):
    db = background_session_factory()
    try:
        doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
        if doc:
            doc.status = DocumentStatus.PROCESSING.value
            db.commit()

        result = ingest_document(file_path)
        texts, tables, images = result["texts"], result["tables"], result["images"]

        text_summaries = summarize_texts([t.text for t in texts])
        table_summaries = summarize_tables(tables) if tables else []
        image_summaries = summarize_images(images) if images else []

        logger.debug("All summaries for document %s success!", doc_id)

        stats = add_documents_to_retriever(
            texts=texts,
            text_summaries=text_summaries,
            tables=tables,
            table_summaries=table_summaries,
            images=images,
            image_summaries=image_summaries,
            document_id=doc_id,
            filename=filename,
        )

        if doc:
            doc.status = DocumentStatus.READY.value
            doc.chunk_count = int(stats.get("total_chunks", 0))
            db.commit()
    except Exception:
        logger.exception("Document processing failed for %s (%s)", filename, doc_id)
        if doc:
            try:
                doc.status = DocumentStatus.FAILED.value
                db.commit()
            except Exception:
                logger.exception("Failed to update document status to failed")
        raise
    finally:
        db.close()


@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    db: DbSession,
    _: CurrentAdmin,
    file: UploadFile = File(...),
):
    settings = get_settings()

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '{ext}' not allowed. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File exceeds maximum size of {settings.MAX_FILE_SIZE_MB}MB",
        )

    signatures = MAGIC_BYTES.get(ext)
    if signatures is not None and not any(contents[:len(sig)] == sig for sig in signatures):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File content does not match expected format.",
        )

    upload_dir = "data/raw"
    os.makedirs(upload_dir, exist_ok=True)
    safe_filename = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = f"{upload_dir}/{safe_filename}"
    with open(file_path, "wb") as f:
        f.write(contents)

    doc = Document(
        filename=file.filename,
        file_path=file_path,
        status=DocumentStatus.UPLOADED.value,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    background_tasks.add_task(process_document, str(doc.id), file_path, file.filename)

    return {"id": str(doc.id), "filename": doc.filename, "status": "processing", "message": "Document uploaded successfully. Ingestion in progress."}


@router.get("/")
async def list_documents(
    db: DbSession,
    _: CurrentAdmin,
    status_filter: str = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    query = db.query(Document)
    if status_filter:
        query = query.filter(Document.status == status_filter)
    total = query.count()
    docs = query.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "documents": [
            {
                "id": str(d.id),
                "filename": d.filename,
                "status": d.status,
                "chunk_count": d.chunk_count,
                "created_at": d.created_at.isoformat() if d.created_at else None,
                "metadata": json.loads(d.metadata_json) if d.metadata_json else {},
            }
            for d in docs
        ],
    }


@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: DbSession, _: CurrentAdmin):
    doc = get_document_or_404(db, doc_id)
    check_not_processing(doc)
    delete_document_vectors_safe(document_id=doc_id)
    db.delete(doc)
    db.commit()
    return {"message": "Document and associated data deleted successfully."}


@router.post("/reprocess/{doc_id}", status_code=status.HTTP_202_ACCEPTED)
async def reprocess_document(
    doc_id: str,
    background_tasks: BackgroundTasks,
    db: DbSession,
    _: CurrentAdmin,
):
    doc = get_document_or_404(db, doc_id)
    check_not_processing(doc)
    if not os.path.exists(doc.file_path):
        raise HTTPException(status_code=400, detail="Original file not found on disk")
    delete_document_vectors_safe(document_id=doc_id)
    doc.status = DocumentStatus.PENDING.value
    doc.chunk_count = None
    db.commit()
    background_tasks.add_task(process_document, doc_id, doc.file_path, doc.filename)
    return {"id": doc_id, "filename": doc.filename, "status": "reprocessing", "message": "Document re-ingestion started."}
