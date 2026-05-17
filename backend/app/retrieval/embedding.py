"""Embedding wrapper for DashScope text-embedding-v3."""
from openai import OpenAI
from backend.app.config import settings


class EmbeddingService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
        )
        self.model = settings.embedding_model_name

    def embed(self, text: str | list[str]) -> list[list[float]]:
        """Generate embeddings for one or more texts."""
        if isinstance(text, str):
            text = [text]

        response = self.client.embeddings.create(
            model=self.model,
            input=text,
        )
        return [d.embedding for d in response.data]

    def embed_query(self, query: str) -> list[float]:
        """Single query embedding."""
        return self.embed(query)[0]

    def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Batch document embeddings."""
        return self.embed(documents)
