from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Body
from pydantic import BaseModel
from app.rag.pipeline import query_rag

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    result = await query_rag(request.query)
    return {
        "response": result["response"],
        "session_id": request.session_id,
        "sources": result.get("sources", []),
    }


from app.core.deps import CurrentAdmin  # noqa: E402


@router.post("/api/admin/chat", response_model=ChatResponse)
async def admin_chat(request: ChatRequest, _: CurrentAdmin):
    result = await query_rag(request.query)
    return {
        "response": result["response"],
        "session_id": request.session_id,
        "sources": result.get("sources", []),
    }
