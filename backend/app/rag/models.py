from langchain_ollama import ChatOllama, OllamaEmbeddings
from app.core.config import get_settings


def get_llm(model: str = "llama3.2:3b", temperature: float= 0):
    settings = get_settings()
    return ChatOllama(
        model=model,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=temperature,
    )

def get_embeddings() -> OllamaEmbeddings:
    settings = get_settings()
    return OllamaEmbeddings(
        model="qwen3-embedding:0.6b",
        base_url=settings.OLLAMA_BASE_URL,
    )