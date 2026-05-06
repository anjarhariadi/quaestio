from typing import List, Dict, Any
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_postgres import PostgresByteStore
from langchain_ollama import OllamaEmbeddings
from langchain.retrievers.multi_vector import MultiVectorRetriever
from langchain_core.documents import Document
from app.core.config import get_settings


def init_retriever(collection_name: str = "multi_modal_rag"):
    settings = get_settings()

    # 1. Qdrant Vector Store (for summaries)
    embeddings = get_embeddings()
    vectorstore = QdrantVectorStore(
        collection_name=collection_name,
        embedding=embeddings,
        url=settings.QDRANT_URL,
        retrieval_mode=RetrievalMode.DENSE,
    )

    # 2. PostgreSQL Byte Store (for original documents)
    store = PostgresByteStore(
        connection_string=settings.POSTGRES_URL,
        collection_name=f"{collection_name}_docstore",
    )

    # 3. MultiVectorRetriever
    retriever = MultiVectorRetriever(
        vectorstore=vectorstore,
        byte_store=store,
        id_key="doc_id",
        search_kwargs={"k": 5}
    )
    return retriever


async def add_documents_to_retriever(
    retriever,
    texts: List,
    text_sumaries: List[str],
    tables: List = None,
    table_sumaries: List[str] = None,
    images: List[str] = None,
    image_sumaries: List[str] = None,
):
    """Add documents with summaries to retriever."""
    # Add text summaries
    if text_sumaries:
        doc_ids = [str(uuid.uuid4()) for _ in texts]
        summary_texts = [
            Document(page_content=summary, metadata={"doc_id": doc_ids[i]})
            for i, summary in enumerate(text_sumaries)
        ]
        retriever.vectorstore.add_documents(summary_texts)
        retriever.byte_store.mset(list(zip(doc_ids, [t.text.encode() for t in texts])))

    # Add table summaries
    if tables and table_sumaries:
        table_ids = [str(uuid.uuid4()) for _ in tables]
        summary_tables = [
            Document(page_content=summary, metadata={"doc_id": table_ids[i]})
            for i, summary in enumerate(table_sumaries)
        ]
        retriever.vectorstore.add_documents(summary_tables)
        retriever.byte_store.mset(list(zip(table_ids, [str(t).encode() for t in tables])))

    # Add image summaries
    if images and image_sumaries:
        img_ids = [str(uuid.uuid4()) for _ in images]
        summary_imgs = [
            Document(page_content=summary, metadata={"doc_id": img_ids[i]})
            for i, summary in enumerate(image_sumaries)
        ]
        retriever.vectorstore.add_documents(summary_imgs)
        retriever.byte_store.mset(list(zip(img_ids, [img.encode() for img in images])))
