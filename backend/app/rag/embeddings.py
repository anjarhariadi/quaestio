from langchain_ollama import OllamaEmbeddings
from app.core.config import get_settings


def get_embeddings() -> OllamaEmbeddings:
    settings = get_settings()
    return OllamaEmbeddings(
        model="qwen3-embedding:0.6b",
        base_url=settings.OLLAMA_BASE_URL,
    )
