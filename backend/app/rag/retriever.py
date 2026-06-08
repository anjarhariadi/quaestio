import uuid
from typing import List, Dict, Any, Tuple
from app.rag.models import get_embeddings
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_core.documents import Document
from app.rag.store import SqlByteStore
from app.core.config import get_settings


def init_vectorstore(collection_name: str = "multi_modal_rag"):
    settings = get_settings()
    embeddings = get_embeddings()
    return QdrantVectorStore(
        collection_name=collection_name,
        embedding=embeddings,
        url=settings.QDRANT_URL,
        retrieval_mode=RetrievalMode.DENSE,
    )


def init_retriever(collection_name: str = "multi_modal_rag"):
    vectorstore = init_vectorstore(collection_name)
    return vectorstore.as_retriever(search_kwargs={"k": 5})


def init_byte_store(collection_name: str = "multi_modal_rag"):
    return SqlByteStore(collection_name=f"{collection_name}_docstore")

async def add_documents_to_retriever(
    texts: List,
    text_summaries: List[str],
    tables: List = None,
    table_summaries: List[str] = None,
    images: List[str] = None,
    image_summaries: List[str] = None,
    collection_name: str = "multi_modal_rag",
) -> Dict[str, Any]:
    vectorstore = init_vectorstore(collection_name)
    byte_store = init_byte_store(collection_name)
    retriever_docs = []
    byte_entries: List[Tuple[str, bytes]] = []

    if text_summaries:
        doc_ids = [str(uuid.uuid4()) for _ in texts]
        for i, summary in enumerate(text_summaries):
            retriever_docs.append(
                Document(page_content=summary, metadata={"doc_id": doc_ids[i], "type": "text"})
            )
        for i, t in enumerate(texts):
            byte_entries.append((doc_ids[i], t.text.encode()))

    if tables and table_summaries:
        table_ids = [str(uuid.uuid4()) for _ in tables]
        for i, summary in enumerate(table_summaries):
            retriever_docs.append(
                Document(page_content=summary, metadata={"doc_id": table_ids[i], "type": "table"})
            )
        for i, t in enumerate(tables):
            byte_entries.append((table_ids[i], str(t).encode()))

    if images and image_summaries:
        img_ids = [str(uuid.uuid4()) for _ in images]
        for i, summary in enumerate(image_summaries):
            retriever_docs.append(
                Document(page_content=summary, metadata={"doc_id": img_ids[i], "type": "image"})
            )
        for i, img in enumerate(images):
            byte_entries.append((img_ids[i], img.encode()))

    if retriever_docs:
        vectorstore.add_documents(retriever_docs)
    if byte_entries:
        byte_store.mset(byte_entries)

    return {
        "total_chunks": len(retriever_docs),
    }


def retrieve_with_originals(
    query: str,
    k: int = 5,
    collection_name: str = "multi_modal_rag",
) -> Dict[str, Any]:
    vectorstore = init_vectorstore(collection_name)
    byte_store = init_byte_store(collection_name)

    results = vectorstore.similarity_search(query, k=k)
    b64_images = []
    text_docs = []

    for doc in results:
        doc_id = doc.metadata.get("doc_id")
        doc_type = doc.metadata.get("type", "text")
        original = None
        if doc_id:
            original_bytes = byte_store.mget([doc_id])
            if original_bytes and original_bytes[0] is not None:
                original = original_bytes[0]

        if doc_type == "image" and original:
            b64_images.append(original.decode())
        elif original:
            text_docs.append(Document(page_content=original.decode(), metadata=doc.metadata))
        else:
            text_docs.append(doc)

    return {
        "images": b64_images,
        "texts": text_docs,
        "sources": [
            {
                "content_preview": doc.page_content[:200],
                "type": doc.metadata.get("type", "text"),
            }
            for doc in results
        ],
    }
