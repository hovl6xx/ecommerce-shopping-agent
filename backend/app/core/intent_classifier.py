"""Intent classification — LLM-based for Phase 3."""
from backend.app.llm.qwen_client import QwenClient

INTENT_GREETING = "GREETING"
INTENT_RECOMMENDATION = "RECOMMENDATION"
INTENT_COMPARISON = "COMPARISON"
INTENT_INQUIRY = "PRODUCT_INQUIRY"
INTENT_CHITCHAT = "CHITCHAT"

CLASSIFY_PROMPT = """判断以下用户消息的意图，只输出意图类别名称。

意图类别及说明：
- GREETING: 问候、打招呼（如"你好"、"在吗"、"嗨"）
- RECOMMENDATION: 请求推荐商品、帮找某类商品（如"推荐一款耳机"、"有什么好的手机"）
- COMPARISON: 对比多个商品（如"A和B哪个好"、"这三款有什么区别"、"对比一下"）
- PRODUCT_INQUIRY: 询问具体商品信息（参数、价格、库存、售后等）
- CHITCHAT: 闲聊、寒暄、无关话题、感谢、告别

用户消息：{query}
意图："""

GREETING_KEYWORDS = {"你好", "您好", "hi", "hello", "嗨", "在吗", "在不在", "hey", "早上好", "晚上好", "晚安"}


class IntentClassifier:
    def __init__(self):
        self.llm = QwenClient()

    def classify(self, message: str) -> str:
        """Classify user intent using LLM. Falls back to keyword matching."""
        msg_stripped = message.strip().lower()

        # Fast path: obvious greetings
        if msg_stripped in GREETING_KEYWORDS or len(msg_stripped) <= 3:
            return INTENT_GREETING

        # Fast path: obvious comparisons
        for kw in ["对比", "比较", "哪个好", "区别", "差别", "还是", "vs"]:
            if kw in msg_stripped:
                return INTENT_COMPARISON

        # LLM classification
        try:
            prompt = CLASSIFY_PROMPT.format(query=message)
            result = self.llm.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            result = result.strip().upper()
            for intent in [INTENT_GREETING, INTENT_RECOMMENDATION, INTENT_COMPARISON,
                           INTENT_INQUIRY, INTENT_CHITCHAT]:
                if intent in result:
                    return intent
        except Exception:
            pass

        # Fallback
        return INTENT_RECOMMENDATION
