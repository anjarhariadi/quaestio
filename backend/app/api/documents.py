import uuid
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session
from app.core.deps import DbSession, CurrentAdmin
from app.db.models.document import Document
from app.rag.ingestion import ingest_document
from app.rag.summarizer import summarize_texts, summarize_tables, summarize_images
from app.rag.retriever import init_retriever, add_documents_to_retriever

router = APIRouter(prefix="/api/documents", tags=["documents"])


async def process_document(doc_id: str, file_path: str, filename: str, db: Session):
    """Background task to ingest and index document."""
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

        retriever = init_retriever()
        await add_documents_to_retriever(
            retriever, texts, text_summaries, tables, table_summaries, images, image_summaries
        )

        if doc:
            doc.status = "ready"
            doc.chunk_count = str(len(texts) + len(tables) + len(images))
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
    import os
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
    return [{"id": str(d.id), "filename": d.filename, "status": d.status} for d in query.all()]


@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: DbSession, _: CurrentAdmin):
    doc = db.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}
