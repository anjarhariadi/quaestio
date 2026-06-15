import uuid
from functools import lru_cache
from typing import List, Dict, Any, Optional
from app.rag.embeddings import get_embeddings
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_core.documents import Document
from langchain_classic.retrievers.multi_vector import MultiVectorRetriever
from langchain_classic.storage._lc_store import create_kv_docstore
from app.db.store import SqlByteStore
from app.core.config import get_settings


@lru_cache(maxsize=1)
def init_vectorstore(collection_name: str = "multi_modal_rag"):
    from qdrant_client import QdrantClient
    from qdrant_client.http.models import VectorParams, Distance
    settings = get_settings()
    embeddings = get_embeddings()
    client = QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY,
        check_compatibility=False,
    )
    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=settings.EMBEDDING_DIMENSION, distance=Distance.COSINE),
        )
    return QdrantVectorStore(
        client=client,
        collection_name=collection_name,
        embedding=embeddings,
        retrieval_mode=RetrievalMode.DENSE,
        validate_collection_config=False,
    )


@lru_cache(maxsize=1)
def init_retriever(collection_name: str = "multi_modal_rag"):
    vectorstore = init_vectorstore(collection_name)
    byte_store = SqlByteStore(collection_name=f"{collection_name}_docstore")
    return MultiVectorRetriever(
        vectorstore=vectorstore,
        byte_store=byte_store,
        id_key="doc_id",
    )


def add_documents_to_retriever(
    texts: List,
    text_summaries: List[str],
    tables: List = None,
    table_summaries: List[str] = None,
    images: List[str] = None,
    image_summaries: List[str] = None,
    collection_name: str = "multi_modal_rag",
    document_id: Optional[str] = None,
    filename: Optional[str] = None,
) -> Dict[str, Any]:
    retriever = init_retriever(collection_name)
    id_key = "doc_id"
    total_chunks = 0

    base_metadata = {}
    if document_id:
        base_metadata["document_id"] = document_id
    if filename:
        base_metadata["filename"] = filename

    if text_summaries:
        doc_ids = [str(uuid.uuid4()) for _ in texts]
        summary_texts = [
            Document(page_content=s, metadata={id_key: doc_ids[i], "type": "text", **base_metadata})
            for i, s in enumerate(text_summaries)
        ]
        text_docs = [Document(page_content=t.text, metadata={"type": "text", **base_metadata}) for t in texts]
        retriever.vectorstore.add_documents(summary_texts)
        retriever.docstore.mset(list(zip(doc_ids, text_docs)))
        total_chunks += len(texts)

    if tables and table_summaries:
        table_ids = [str(uuid.uuid4()) for _ in tables]
        summary_tables = [
            Document(page_content=s, metadata={id_key: table_ids[i], "type": "table", **base_metadata})
            for i, s in enumerate(table_summaries)
        ]
        table_docs = [Document(page_content=str(t), metadata={"type": "table", **base_metadata}) for t in tables]
        retriever.vectorstore.add_documents(summary_tables)
        retriever.docstore.mset(list(zip(table_ids, table_docs)))
        total_chunks += len(tables)

    if images and image_summaries:
        img_ids = [str(uuid.uuid4()) for _ in images]
        summary_img = [
            Document(page_content=s, metadata={id_key: img_ids[i], "type": "image", **base_metadata})
            for i, s in enumerate(image_summaries)
        ]
        img_docs = [Document(page_content=img, metadata={"type": "image", **base_metadata}) for img in images]
        retriever.vectorstore.add_documents(summary_img)
        retriever.docstore.mset(list(zip(img_ids, img_docs)))
        total_chunks += len(images)

    return {"total_chunks": total_chunks}


def get_vectorstore_client(collection_name: str = "multi_modal_rag"):
    vectorstore = init_vectorstore(collection_name)
    return vectorstore.client


def delete_document_vectors(
    document_id: str,
    collection_name: str = "multi_modal_rag",
):
    from qdrant_client.http import models as qdrant_models

    client = get_vectorstore_client(collection_name)
    byte_store = SqlByteStore(collection_name=f"{collection_name}_docstore")
    docstore = create_kv_docstore(byte_store)
    id_key = "doc_id"

    scroll_result = client.scroll(
        collection_name=collection_name,
        scroll_filter=qdrant_models.Filter(
            must=[
                qdrant_models.FieldCondition(
                    key="metadata.document_id",
                    match=qdrant_models.MatchValue(value=document_id),
                )
            ]
        ),
        limit=10000,
    )
    points, _ = scroll_result
    doc_ids = [p.payload.get("metadata", {}).get(id_key) for p in points if p.payload]
    doc_ids = [d for d in doc_ids if d]

    if doc_ids:
        client.delete(
            collection_name=collection_name,
            points_selector=qdrant_models.Filter(
                must=[
                    qdrant_models.FieldCondition(
                        key="metadata.document_id",
                        match=qdrant_models.MatchValue(value=document_id),
                    )
                ]
            ),
        )

    if doc_ids:
        docstore.mdelete(doc_ids)
