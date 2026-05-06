from langchain_ollama import ChatOllama
from app.core.config import get_settings


def get_llm(model: str = "llama3.2:3b"):
    settings = get_settings()
    return ChatOllama(
        model=model,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0,  # Deterministic for factual RAG
    )
