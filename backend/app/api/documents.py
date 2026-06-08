import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session
from app.core.deps import DbSession, CurrentAdmin
from app.db.models.document import Document
from app.rag.ingestion import ingest_document
from app.rag.summarizer import summarize_texts, summarize_tables, summarize_images
from app.rag.retriever import add_documents_to_retriever

router = APIRouter(prefix="/api/documents", tags=["documents"])


async def process_document(doc_id: str, file_path: str, filename: str, db: Session):
    try:
        doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
        if doc:
            doc.status = "processing"
            db.commit()

        result = ingest_document(file_path)
        texts, tables, images = result["texts"], result["tables"], result["images"]

        text_summaries = await summarize_texts([t.text for t in texts])
        table_summaries = await summarize_tables(tables) if tables else []
        image_summaries = await summarize_images(images) if images else []

        stats = await add_documents_to_retriever(
            texts=texts,
            text_summaries=text_summaries,
            tables=tables,
            table_summaries=table_summaries,
            images=images,
            image_summaries=image_summaries,
        )

        if doc:
            doc.status = "ready"
            doc.chunk_count = str(stats.get("total_chunks", 0))
            db.commit()
    except Exception as e:
        if doc:
            doc.status = "failed"
            db.commit()
        raise


@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    db: DbSession,
    _: CurrentAdmin,
    file: UploadFile = File(...),
):
    upload_dir = "data/raw"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = f"{upload_dir}/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    doc = Document(
        filename=file.filename,
        file_path=file_path,
        status="uploaded",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    background_tasks.add_task(process_document, str(doc.id), file_path, file.filename, db)

    return {"id": str(doc.id), "filename": doc.filename, "status": "processing"}


@router.get("/")
async def list_documents(db: DbSession, _: CurrentAdmin, status: str = Query(None)):
    query = db.query(Document)
    if status:
        query = query.filter(Document.status == status)
    return [{"id": str(d.id), "filename": d.filename, "status": d.status, "chunk_count": d.chunk_count} for d in query.all()]


@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: DbSession, _: CurrentAdmin):
    doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}
