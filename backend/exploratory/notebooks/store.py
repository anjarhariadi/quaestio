from typing import Any, Dict, List
import uuid
import chromadb

def generate_uuid() -> str:
    return str(uuid.uuid4())

class ChromaDBStore:
    __slots__ = "client", "collection"
    
    def __init__(self, embeder, collection_name: str = "rag_learn", directory: str = "chroma"):
        self.client = chromadb.PersistentClient(path=directory)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=embeder
        )
    
    def add(self, documents: List[dict], metadatas: List[dict]):
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=[generate_uuid() for _ in range(len(documents))]
        )
    
    def query(self, query: str, k: int = 4):
        return self.collection.query(query_texts=[query], n_results=k)
    
    def delete(self, ids: List[str]) -> None:
        self.collection.delete(ids=ids)
    
    def count(self) -> int:
        return self.collection.count()
    
    def clear(self) -> None:
        results = self.collection.get()
        all_ids = results['ids']
        if all_ids:
            self.collection.delete(ids=all_ids)
    
    def get(self, ids: List[str] = None) -> Dict[str, Any]:
        return self.collection.get(ids=ids)

def get_store(embeder):
    return ChromaDBStore(embeder)