"""Chat endpoints — synchronous (Phase 1) and streaming (Phase 2)."""
import json
import time
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from backend.app.models.schemas import ChatRequest, ChatResponse
from backend.app.core.rag_engine import RAGEngine

router = APIRouter()
rag_engine = RAGEngine()


@router.post("/chat/sync", response_model=ChatResponse)
async def chat_sync(req: ChatRequest):
    """Phase 1: synchronous chat — returns full response at once."""
    result = rag_engine.process(
        req.message, req.session_id, req.image_base64
    )
    return ChatResponse(
        reply=result["reply"],
        products=result.get("products", []),
        error=result.get("error"),
    )


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """Phase 2: streaming chat — SSE text/event-stream."""
    async def event_generator():
        for event in rag_engine.process_stream(
            req.message, req.session_id, req.image_base64
        ):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
