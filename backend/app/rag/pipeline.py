from typing import Dict, Any
from base64 import b64decode
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama
from app.rag.retriever import init_retriever


def parse_docs(docs):
    """Split base64-encoded images and text documents."""
    b64, texts = [], []
    for doc in docs:
        try:
            if isinstance(doc, bytes):
                b64decode(doc)
                b64.append(doc)
            elif hasattr(doc, 'text'):
                texts.append(doc)
        except Exception:
            if hasattr(doc, 'text'):
                texts.append(doc)
    return {"images": b64, "texts": texts}


def build_prompt(kwargs):
    docs_by_type = kwargs["context"]
    user_question = kwargs["question"]

    context_text = ""
    if docs_by_type["texts"]:
        for text_element in docs_by_type["texts"]:
            context_text += text_element.text + "\n\n"

    prompt_content = [{"type": "text", "text": f"""
Answer the question based only on the following context, which can include text, tables, and images.
If the context doesn't contain the answer, say "I don't have enough information to answer this question."

Context: {context_text}
Question: {user_question}
"""}]

    if docs_by_type["images"]:
        for image in docs_by_type["images"]:
            prompt_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image}"},
            })

    return ChatPromptTemplate.from_messages([
        HumanMessage(content=prompt_content)
    ])


def get_chain():
    retriever = init_retriever()
    llm = ChatOllama(model="llama3.2:3b", temperature=0)

    chain = (
        {
            "context": retriever | RunnableLambda(parse_docs),
            "question": RunnablePassthrough(),
        }
        | RunnableLambda(build_prompt)
        | llm
        | StrOutputParser()
    )
    return chain


async def query_rag(question: str) -> Dict[str, Any]:
    chain = get_chain()
    response = await chain.ainvoke(question)
    return {"response": response}
