from functools import lru_cache
from typing import List
from app.rag.models import TaskType, get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


@lru_cache(maxsize=2)
def get_text_summarizer():
    prompt = ChatPromptTemplate.from_template("""
You are an assistant tasked with summarizing tables and text.
Give a concise summary of the table or text.

Respond only with the summary, no additional comment.
Do not start your message by saying "Here is a summary" or anything like that.
Just give the summary as it is.

Table or text chunk: {element}
""")
    model = get_llm(task=TaskType.Chat, temperature=0.5)
    return prompt | model | StrOutputParser()


@lru_cache(maxsize=2)
def get_image_summarizer():
    prompt = ChatPromptTemplate.from_messages([
        ("user", [
            {"type": "text", "text": "Describe the image in detail. Be specific about charts, graphs, or diagrams."},
            {"type": "image_url", "image_url": {"url": "{image}"}},
        ])
    ])
    model = get_llm(task=TaskType.Summarize, temperature=0.5)
    return prompt | model | StrOutputParser()


def summarize_texts(texts: List[str], max_concurrency: int = 3) -> List[str]:
    chain = get_text_summarizer()
    return chain.batch(texts, {"max_concurrency": max_concurrency})


def summarize_tables(tables: List, max_concurrency: int = 3) -> List[str]:
    table_html = [t.metadata.text_as_html for t in tables if hasattr(t.metadata, 'text_as_html')]
    chain = get_text_summarizer()
    return chain.batch(table_html, {"max_concurrency": max_concurrency})


def summarize_images(images: List[str], max_concurrency: int = 3) -> List[str]:
    chain = get_image_summarizer()
    image_urls = [f"data:image/jpeg;base64,{img}" for img in images]
    return chain.batch(image_urls, {"max_concurrency": max_concurrency})
