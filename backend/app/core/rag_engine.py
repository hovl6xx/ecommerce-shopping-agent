"""RAG pipeline orchestrator — Phase 3 with intent routing.

Full pipeline: intent classify -> route -> query rewrite -> hybrid search -> rerank -> generate
Routes: GREETING | RECOMMENDATION | COMPARISON | INQUIRY | CHITCHAT
"""

from backend.app.config import settings
from backend.app.llm.qwen_client import QwenClient
from backend.app.llm.qwen_vl_client import QwenVLClient
from backend.app.llm.prompts import (
    SYSTEM_PROMPT,
    GREETING_REPLY,
    NO_RESULTS_REPLY,
)
from backend.app.retrieval.hybrid_search import HybridSearch
from backend.app.retrieval.reranker import Reranker
from backend.app.core.conversation import ConversationManager
from backend.app.core.query_rewriter import QueryRewriter
from backend.app.core.intent_classifier import (
    IntentClassifier,
    INTENT_GREETING,
    INTENT_COMPARISON,
    INTENT_RECOMMENDATION,
    INTENT_INQUIRY,
    INTENT_CHITCHAT,
)
from backend.app.core.comparison_engine import ComparisonEngine

CHITCHAT_REPLY = "我是智能导购小慧，专门帮您挑选商品。您可以告诉我您想买什么，比如「推荐一款2000元以内的降噪耳机」，我会尽力帮您找到最合适的！"


class RAGEngine:
    def __init__(self):
        self.llm = QwenClient()
        self.vl_client = QwenVLClient()
        self.hybrid_search = HybridSearch()
        self.reranker = Reranker()
        self.query_rewriter = QueryRewriter()
        self.intent_classifier = IntentClassifier()
        self.comparison = ComparisonEngine()
        self.conversation = ConversationManager()

    def process(
        self, message: str, session_id: str = "default", image_base64: str = None
    ) -> dict:
        """Phase 3: intent-aware synchronous RAG pipeline."""
        try:
            # Step 0: Image -> text
            if image_base64:
                image_desc = self.vl_client.describe_image(image_base64)
                suffix = f"\n[图片描述: {image_desc}]" if message.strip() else f"帮我找类似商品。图片描述: {image_desc}"
                message = message + suffix if message.strip() else suffix

            # Step 1: Intent classification
            intent = self.intent_classifier.classify(message)

            # Step 2: Route by intent
            if intent == INTENT_GREETING:
                return self._handle_greeting(session_id, message)

            if intent == INTENT_CHITCHAT:
                return self._handle_chitchat(session_id, message)

            if intent == INTENT_COMPARISON:
                return self._handle_comparison(session_id, message)

            # RECOMMENDATION / INQUIRY: standard RAG pipeline
            return self._handle_rag(session_id, message)

        except Exception as e:
            return {"reply": "抱歉，服务暂时不可用，请稍后再试。", "products": [], "error": str(e)}

    def process_stream(
        self, message: str, session_id: str = "default", image_base64: str = None
    ):
        """Phase 3: intent-aware streaming RAG pipeline."""
        try:
            # Step 0: Image -> text
            if image_base64:
                yield {"type": "thinking", "content": "正在识别图片中的商品..."}
                image_desc = self.vl_client.describe_image(image_base64)
                yield {"type": "thinking", "content": f"图片识别: {image_desc[:100]}..."}
                suffix = f"\n[图片描述: {image_desc}]" if message.strip() else f"帮我找类似商品。图片描述: {image_desc}"
                message = message + suffix if message.strip() else suffix

            # Step 1: Intent classification
            yield {"type": "thinking", "content": "正在理解您的意图..."}
            intent = self.intent_classifier.classify(message)

            # Step 2: Route
            if intent == INTENT_GREETING:
                self.conversation.add(session_id, "user", message)
                for char in GREETING_REPLY:
                    yield {"type": "token", "content": char}
                self.conversation.add(session_id, "assistant", GREETING_REPLY)
                yield {"type": "products", "content": []}
                yield {"type": "done"}
                return

            if intent == INTENT_CHITCHAT:
                self.conversation.add(session_id, "user", message)
                for char in CHITCHAT_REPLY:
                    yield {"type": "token", "content": char}
                self.conversation.add(session_id, "assistant", CHITCHAT_REPLY)
                yield {"type": "products", "content": []}
                yield {"type": "done"}
                return

            if intent == INTENT_COMPARISON:
                yield {"type": "thinking", "content": "正在为您对比商品..."}
                result = self.comparison.compare(message, session_id)
                reply = result["reply"]
                products = result["products"]
                self.conversation.add(session_id, "user", message)
                self.conversation.add(session_id, "assistant", reply)
                for char in reply:
                    yield {"type": "token", "content": char}
                yield {"type": "products", "content": products}
                yield {"type": "done"}
                return

            # RECOMMENDATION / INQUIRY: standard streaming RAG
            yield from self._stream_rag(session_id, message)

        except Exception as e:
            yield {"type": "error", "content": str(e)}

    # ── Intent handlers ──────────────────────────────────────────

    def _handle_greeting(self, session_id: str, message: str) -> dict:
        self.conversation.add(session_id, "user", message)
        reply = GREETING_REPLY
        self.conversation.add(session_id, "assistant", reply)
        return {"reply": reply, "products": [], "error": None}

    def _handle_chitchat(self, session_id: str, message: str) -> dict:
        self.conversation.add(session_id, "user", message)
        self.conversation.add(session_id, "assistant", CHITCHAT_REPLY)
        return {"reply": CHITCHAT_REPLY, "products": [], "error": None}

    def _handle_comparison(self, session_id: str, message: str) -> dict:
        self.conversation.add(session_id, "user", message)
        result = self.comparison.compare(message, session_id)
        reply = result["reply"]
        products = result["products"]
        self.conversation.add(session_id, "assistant", reply)
        return {"reply": reply, "products": products, "error": None}

    def _handle_rag(self, session_id: str, message: str) -> dict:
        """Standard RAG: rewrite -> hybrid search -> rerank -> generate."""
        rewritten = self.query_rewriter.rewrite(message)
        candidates = self.hybrid_search.search(rewritten, top_k=10)

        if not candidates:
            self.conversation.add(session_id, "user", message)
            self.conversation.add(session_id, "assistant", NO_RESULTS_REPLY)
            return {"reply": NO_RESULTS_REPLY, "products": [], "error": None}

        products = self.reranker.rerank(rewritten, candidates)
        context = self._format_products_context(products)
        history = self.conversation.get_history(session_id)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(
                context=context, history=history or "(无历史对话)")},
            {"role": "user", "content": message},
        ]

        reply = self.llm.chat(messages)
        self.conversation.add(session_id, "user", message)
        self.conversation.add(session_id, "assistant", reply)
        return {"reply": reply, "products": products, "error": None}

    def _stream_rag(self, session_id: str, message: str):
        """Streaming RAG pipeline."""
        yield {"type": "thinking", "content": "正在优化检索关键词..."}
        rewritten = self.query_rewriter.rewrite(message)

        yield {"type": "thinking", "content": "正在检索相关商品..."}
        candidates = self.hybrid_search.search(rewritten, top_k=10)

        if not candidates:
            self.conversation.add(session_id, "user", message)
            for char in NO_RESULTS_REPLY:
                yield {"type": "token", "content": char}
            self.conversation.add(session_id, "assistant", NO_RESULTS_REPLY)
            yield {"type": "products", "content": []}
            yield {"type": "done"}
            return

        yield {"type": "thinking", "content": "正在为您筛选最佳商品..."}
        products = self.reranker.rerank(rewritten, candidates)

        context = self._format_products_context(products)
        history = self.conversation.get_history(session_id)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(
                context=context, history=history or "(无历史对话)")},
            {"role": "user", "content": message},
        ]

        full_reply = ""
        for token in self.llm.chat_stream(messages):
            full_reply += token
            yield {"type": "token", "content": token}

        self.conversation.add(session_id, "user", message)
        self.conversation.add(session_id, "assistant", full_reply)
        yield {"type": "products", "content": products}
        yield {"type": "done"}

    # ── Helpers ──────────────────────────────────────────────────

    @staticmethod
    def _format_products_context(products: list[dict]) -> str:
        lines = []
        for i, p in enumerate(products, 1):
            lines.append(
                f"{i}. [{p.get('brand','')}] {p.get('name','')} — "
                f"¥{p.get('price',0):.0f} | {p.get('category','')} | "
                f"{p.get('description','')[:200]}"
            )
        return "\n".join(lines)
