"""Hybrid retrieval: BM25 keyword + Vector semantic + RRF fusion."""
from rank_bm25 import BM25Okapi
from backend.app.retrieval.embedding import EmbeddingService
from backend.app.retrieval.vector_store import VectorStore
from backend.app.config import settings


class HybridSearch:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.bm25: BM25Okapi | None = None
        self.bm25_docs: list[dict] = []
        self._build_bm25_index()

    def _build_bm25_index(self):
        """Build BM25 index from all products in vector store."""
        col = self.vector_store._get_collection()
        if col.count() == 0:
            return

        results = col.get(include=["documents", "metadatas"])
        if not results["ids"]:
            return

        # Tokenize documents for BM25
        tokenized = []
        for doc in results["documents"]:
            # Simple character-level + space tokenization for Chinese
            text = doc or ""
            tokens = list(text.replace(" ", ""))
            tokenized.append(tokens)

        self.bm25 = BM25Okapi(tokenized)
        self.bm25_docs = []
        for i, pid in enumerate(results["ids"]):
            meta = results["metadatas"][i] if results["metadatas"] else {}
            self.bm25_docs.append({
                "id": pid,
                "name": meta.get("name", ""),
                "brand": meta.get("brand", ""),
                "category": meta.get("category", ""),
                "price": meta.get("price", 0),
                "description": results["documents"][i] or "",
                "image_url": meta.get("image_url", ""),
            })

    def search(self, query: str, top_k: int = None) -> list[dict]:
        """Hybrid search: vector + BM25 with RRF fusion."""
        top_k = top_k or settings.retrieval_top_k * 2  # Over-fetch for RRF

        # 1. Vector search
        query_emb = self.embedding_service.embed_query(query)
        vec_results = self.vector_store.similarity_search(query_emb, k=top_k)

        # 2. BM25 keyword search
        bm25_results = self._bm25_search(query, k=top_k)

        # 3. RRF fusion
        fused = self._reciprocal_rank_fusion(vec_results, bm25_results, k=60)
        return fused[:settings.retrieval_top_k]

    def _bm25_search(self, query: str, k: int) -> list[dict]:
        """BM25 keyword search."""
        if not self.bm25 or not self.bm25_docs:
            return []

        tokens = list(query.replace(" ", ""))
        scores = self.bm25.get_scores(tokens)

        # Get top-k indices
        indexed = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        results = []
        for idx, score in indexed[:k]:
            if score > 0:
                doc = dict(self.bm25_docs[idx])
                doc["score"] = float(score)
                results.append(doc)
        return results

    @staticmethod
    def _reciprocal_rank_fusion(
        vec_results: list[dict],
        bm25_results: list[dict],
        k: int = 60,
    ) -> list[dict]:
        """RRF: combines two ranked lists into one."""
        scores: dict[str, float] = {}
        docs: dict[str, dict] = {}

        for rank, doc in enumerate(vec_results):
            pid = doc["id"]
            scores[pid] = scores.get(pid, 0) + 1.0 / (k + rank + 1)
            docs[pid] = doc

        for rank, doc in enumerate(bm25_results):
            pid = doc["id"]
            scores[pid] = scores.get(pid, 0) + 1.0 / (k + rank + 1)
            if pid not in docs:
                docs[pid] = doc

        sorted_ids = sorted(scores, key=scores.get, reverse=True)
        result = []
        for pid in sorted_ids:
            doc = docs[pid]
            doc["fusion_score"] = scores[pid]
            result.append(doc)
        return result
