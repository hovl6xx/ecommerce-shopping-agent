"""Chroma vector store wrapper for product search."""
import os
import chromadb
from chromadb.config import Settings as ChromaSettings
from backend.app.config import settings


class VectorStore:
    COLLECTION_NAME = "products"

    def __init__(self):
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def _get_collection(self):
        return self.client.get_or_create_collection(name=self.COLLECTION_NAME)

    def add_products(self, products: list[dict], embeddings: list[list[float]]):
        """Batch insert products with pre-computed embeddings."""
        col = self._get_collection()
        ids = [p["id"] for p in products]
        documents = [
            " ".join([
                p.get("name", ""),
                p.get("brand", ""),
                p.get("category", ""),
                p.get("description", ""),
                p.get("specifications", ""),
                " ".join(p.get("features", [])),
            ])
            for p in products
        ]
        metadatas = [
            {
                "name": p.get("name", ""),
                "brand": p.get("brand", ""),
                "category": p.get("category", ""),
                "price": p.get("price", 0),
                "image_url": p.get("image_url", ""),
            }
            for p in products
        ]
        col.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def similarity_search(self, query_embedding: list[float], k: int = None) -> list[dict]:
        """Vector similarity search returning product dicts."""
        k = k or settings.retrieval_top_k
        col = self._get_collection()
        if col.count() == 0:
            return []

        results = col.query(
            query_embeddings=[query_embedding],
            n_results=min(k, col.count()),
            include=["documents", "metadatas", "distances"],
        )
        if not results["ids"] or not results["ids"][0]:
            return []

        products = []
        for i, pid in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i] if results["metadatas"] else {}
            products.append({
                "id": pid,
                "name": meta.get("name", ""),
                "brand": meta.get("brand", ""),
                "category": meta.get("category", ""),
                "price": meta.get("price", 0),
                "description": results["documents"][0][i] if results["documents"] else "",
                "image_url": meta.get("image_url", ""),
                "score": 1 - (results["distances"][0][i] if results["distances"] else 0),
            })
        return products

    def count(self) -> int:
        return self._get_collection().count()

    def clear(self):
        """Remove all products from the collection."""
        try:
            self.client.delete_collection(name=self.COLLECTION_NAME)
        except Exception:
            pass
