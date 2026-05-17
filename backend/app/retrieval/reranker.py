"""LLM-based re-ranker for refining retrieval results."""
import json
from backend.app.llm.qwen_client import QwenClient
from backend.app.config import settings

RERANK_PROMPT = """你是一个商品检索排序专家。根据用户查询，对以下候选商品进行相关性排序。

用户查询: {query}

候选商品:
{products}

请从最相关到最不相关排序，只输出商品ID列表（JSON数组格式），不要包含其他内容。
示例输出: ["prod_003", "prod_001", "prod_005", "prod_002", "prod_004"]
"""


class Reranker:
    def __init__(self):
        self.llm = QwenClient()

    def rerank(self, query: str, products: list[dict], top_n: int = None) -> list[dict]:
        """Re-rank products using LLM relevance judgment."""
        top_n = top_n or settings.rerank_top_n

        if len(products) <= top_n:
            return products

        # Build product summary for LLM
        lines = []
        for p in products:
            lines.append(
                f"ID: {p['id']} | 名称: {p.get('name','')} | "
                f"品牌: {p.get('brand','')} | 价格: ¥{p.get('price',0):.0f} | "
                f"类别: {p.get('category','')}"
            )
        product_text = "\n".join(lines)

        prompt = RERANK_PROMPT.format(query=query, products=product_text)

        try:
            response = self.llm.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            # Parse JSON array from response
            ranked_ids = json.loads(response.strip().strip("`").strip("json").strip())
        except Exception:
            # Fallback: keep original order
            return products[:top_n]

        # Reorder products by rank
        product_map = {p["id"]: p for p in products}
        reranked = []
        for pid in ranked_ids:
            if pid in product_map:
                reranked.append(product_map[pid])

        # Append any missing products
        for p in products:
            if p["id"] not in ranked_ids:
                reranked.append(p)

        return reranked[:top_n]
