"""Health check endpoint."""
from fastapi import APIRouter
from backend.app.retrieval.vector_store import VectorStore

router = APIRouter()


@router.get("/health")
async def health_check():
    vs = VectorStore()
    return {
        "status": "ok",
        "service": "shopping-agent-api",
        "products_indexed": vs.count(),
    }
