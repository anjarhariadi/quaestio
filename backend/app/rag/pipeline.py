from typing import Dict, Any, List
from base64 import b64decode
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.rag.models import TaskType, get_llm
from app.rag.retriever import init_retriever


def parse_docs(docs: List[Document]) -> Dict[str, list]:
    text = []
    for doc in docs:
        content = doc.page_content
        doc_type = doc.metadata.get("type")
        if doc_type in ("text", "table") or doc_type is None:
            text.append(content)
        else:
            try:
                b64decode(content)
            except Exception:
                text.append(content)
    return {"texts": text}


def build_prompt(kwargs: Dict[str, Any]):
    docs_by_type = kwargs["context"]
    user_question = kwargs["question"]

    context_text = ""
    if docs_by_type["texts"]:
        for text_element in docs_by_type["texts"]:
            context_text += text_element + "\n\n"

    return ChatPromptTemplate.from_messages([
        HumanMessage(content=[{"type": "text", "text": f"""
Answer the question based only on the following context as source, which can include text and tables.
If the context doesn't contain the answer, say "I don't have enough information to answer this question."
When the question is asking to see an image or diagram,
check if the context contains a reference to an image. If it does, inform that the
image is attached and available in the sources view.

Context: {context_text}
Question: {user_question}
"""}]),
    ])


async def query_rag(question: str) -> Dict[str, Any]:
    retriever = init_retriever()
    llm = get_llm(task=TaskType.Chat)

    vectorstore = retriever.vectorstore
    try:
        docs_with_scores = vectorstore.similarity_search_with_score(question, k=3)
    except Exception:
        return {
            "response": "No documents have been indexed yet. Upload a document first.",
            "sources": [],
        }

    if not docs_with_scores:
        return {
            "response": "No documents have been indexed yet. Upload a document first.",
            "sources": [],
        }

    chain = (
        {
            "context": RunnableLambda(lambda q: retriever.invoke(q)) | RunnableLambda(parse_docs),
            "question": RunnablePassthrough(),
        }
        | RunnableLambda(build_prompt)
        | llm
        | StrOutputParser()
    )

    response = await chain.ainvoke(question)

    docstore = retriever.docstore
    doc_ids = [doc.metadata.get("doc_id") for doc, _ in docs_with_scores]
    originals = {}
    if any(doc_ids):
        valid_ids = [did for did in doc_ids if did]
        fetched = docstore.mget(valid_ids)
        for did, orig in zip(valid_ids, fetched):
            originals[did] = orig

    sources = []
    for doc, score in docs_with_scores:
        source = {
            "content_preview": doc.page_content[:200],
            "type": doc.metadata.get("type", "text"),
            "document": doc.metadata.get("filename", "unknown"),
            "score": round(score, 4),
        }
        if source["type"] == "image":
            doc_id = doc.metadata.get("doc_id")
            original = originals.get(doc_id)
            if original and hasattr(original, 'page_content'):
                img = original.page_content
                if isinstance(img, bytes):
                    img = img.decode("ascii", errors="ignore")
                source["image_preview"] = img.strip()
        sources.append(source)

    return {
        "response": response,
        "sources": sources,
    }
