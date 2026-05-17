"""Query rewriter — Phase 2 placeholder.

Expands user query with synonyms and related terms for better retrieval.
"""
from backend.app.llm.qwen_client import QwenClient
from backend.app.llm.prompts import QUERY_REWRITE_PROMPT


class QueryRewriter:
    def __init__(self):
        self.llm = QwenClient()

    def rewrite(self, query: str) -> str:
        """Use LLM to rewrite query for better retrieval."""
        try:
            prompt = QUERY_REWRITE_PROMPT.format(query=query)
            rewritten = self.llm.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.3,
            )
            return rewritten.strip() or query
        except Exception:
            return query
