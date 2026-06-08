from langchain_ollama import ChatOllama, OllamaEmbeddings
from app.core.config import get_settings
from enum import Enum

class TaskType(Enum):
    Chat = 1
    Summarize = 2

def get_llm(task: TaskType = TaskType.Chat, temperature: float= 0):
    settings = get_settings()
    match task:
        case TaskType.Chat:
            model = settings.OLLAMA_LLM_MODEL
        case TaskType.Summarize:
            model = settings.OLLAMA_SUMMARIZER_MODEL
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