from typing import List
from app.rag.models import get_llm
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def get_text_summarizer():
    prompt = ChatPromptTemplate.from_template("""
You are an assistant tasked with summarizing tables and text.
Give a concise summary of the table or text.

Respond only with the summary, no additional comment.
Do not start your message by saying "Here is a summary" or anything like that.
Just give the summary as it is.

Table or text chunk: {element}
""")
    model = get_llm(temperature=0.5)
    return {"element": lambda x: x} | prompt | model | StrOutputParser()


def get_image_summarizer():
    prompt = ChatPromptTemplate.from_messages([
        ("user", [
            {"type": "text", "text": "Describe the image in detail. Be specific about charts, graphs, or diagrams."},
            {"type": "image_url", "image_url": {"url": "{image}"}},
        ])
    ])
    model = get_llm(model="glm-ocr", temperature=0.5)
    return {"image": lambda x: x} | prompt | model | StrOutputParser()


async def summarize_texts(texts: List[str], max_concurrency: int = 3) -> List[str]:
    chain = get_text_summarizer()
    return await chain.abatch(texts, {"max_concurrency": max_concurrency})


async def summarize_tables(tables: List, max_concurrency: int = 3) -> List[str]:
    table_html = [t.metadata.text_as_html for t in tables if hasattr(t.metadata, 'text_as_html')]
    chain = get_text_summarizer()
    return await chain.abatch(table_html, {"max_concurrency": max_concurrency})


async def summarize_images(images: List[str], max_concurrency: int = 3) -> List[str]:
    chain = get_image_summarizer()
    image_urls = [f"data:image/jpeg;base64,{img}" for img in images]
    return await chain.abatch(image_urls, {"max_concurrency": max_concurrency})
