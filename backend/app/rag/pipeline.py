from typing import Dict, Any
from app.rag.models import get_llm
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.rag.retriever import retrieve_with_originals


def build_prompt(context: Dict[str, Any], question: str):
    context_text = ""
    if context["texts"]:
        for text_element in context["texts"]:
            context_text += text_element.page_content + "\n\n"

    prompt_content = [{"type": "text", "text": f"""
Answer the question based only on the following context, which can include text, tables, and images.
If the context doesn't contain the answer, say "I don't have enough information to answer this question."

Context: {context_text}
Question: {question}
"""}]

    if context["images"]:
        for image in context["images"]:
            prompt_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image}"},
            })

    return ChatPromptTemplate.from_messages([
        HumanMessage(content=prompt_content)
    ])


async def query_rag(question: str) -> Dict[str, Any]:
    context = retrieve_with_originals(question)
    prompt = build_prompt(context, question)
    llm = get_llm()
    chain = prompt | llm | StrOutputParser()
    response = await chain.ainvoke({})
    return {
        "response": response,
        "sources": context.get("sources", []),
    }
