"""Conversation state manager with entity tracking and context summarization.

Phase 3: + entity extraction, topic tracking, context summarization.
"""
from backend.app.llm.qwen_client import QwenClient

SUMMARIZE_PROMPT = """请用1-2句话总结以下对话的核心信息，保留用户关注的关键实体（品牌、品类、预算、偏好等）。

对话历史：
{history}

总结："""


class ConversationManager:
    MAX_HISTORY = 20
    SUMMARIZE_THRESHOLD = 12  # Summarize when exceeding this many messages

    def __init__(self):
        self._sessions: dict[str, list[dict]] = {}
        self._entities: dict[str, dict] = {}    # session_id -> {preferences}
        self._summaries: dict[str, str] = {}    # session_id -> compressed history
        self.llm = QwenClient()

    def add(self, session_id: str, role: str, content: str):
        if session_id not in self._sessions:
            self._sessions[session_id] = []

        self._sessions[session_id].append({"role": role, "content": content})

        # Extract entities from user messages
        if role == "user":
            self._extract_entities(session_id, content)

        # Trigger summarization if threshold exceeded
        if len(self._sessions[session_id]) > self.SUMMARIZE_THRESHOLD:
            self._summarize(session_id)

        # Sliding window
        if len(self._sessions[session_id]) > self.MAX_HISTORY * 2:
            self._sessions[session_id] = self._sessions[session_id][-self.MAX_HISTORY * 2:]

    def get_history(self, session_id: str, max_turns: int = None) -> str:
        """Get formatted conversation history with summary if available."""
        max_turns = max_turns or self.MAX_HISTORY
        msgs = self._sessions.get(session_id, [])
        if not msgs:
            return ""

        parts = []

        # Prepend summary if exists
        if session_id in self._summaries:
            parts.append(f"[对话摘要] {self._summaries[session_id]}")

        # Recent messages
        recent = msgs[-max_turns * 2:]
        for m in recent:
            role = "用户" if m["role"] == "user" else "助手"
            parts.append(f"{role}: {m['content'][:200]}")

        return "\n".join(parts)

    def get_entities(self, session_id: str) -> dict:
        """Get tracked user preferences/entities."""
        return self._entities.get(session_id, {})

    def clear(self, session_id: str):
        self._sessions.pop(session_id, None)
        self._entities.pop(session_id, None)
        self._summaries.pop(session_id, None)

    def _extract_entities(self, session_id: str, content: str):
        """Simple entity extraction: brand, category, budget range."""
        if session_id not in self._entities:
            self._entities[session_id] = {}

        entities = self._entities[session_id]

        # Brand detection
        brands = ["华为", "小米", "OPPO", "vivo", "苹果", "Apple", "三星", "索尼",
                  "佳能", "尼康", "联想", "戴尔", "华硕", "惠普", "Bose", "漫步者",
                  "森海塞尔", "美的", "格力", "海尔", "戴森"]
        for b in brands:
            if b.lower() in content.lower():
                entities["brand"] = b
                break

        # Budget detection
        import re
        budget_patterns = [
            r'(\d+)[块元]以内', r'预算(\d+)', r'(\d+)以内', r'(\d+)-(\d+)',
            r'(\d+)左右', r'不超过(\d+)',
        ]
        for pat in budget_patterns:
            m = re.search(pat, content)
            if m:
                try:
                    entities["budget_max"] = int(m.group(1))
                except (ValueError, IndexError):
                    pass
                break

        self._entities[session_id] = entities

    def _summarize(self, session_id: str):
        """Compress conversation history via LLM summarization."""
        msgs = self._sessions.get(session_id, [])
        if len(msgs) < 6:
            return

        try:
            history_text = "\n".join(
                f"{'用户' if m['role'] == 'user' else '助手'}: {m['content'][:150]}"
                for m in msgs[:-4]  # Summarize older messages, keep last 4 fresh
            )
            prompt = SUMMARIZE_PROMPT.format(history=history_text)
            summary = self.llm.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            self._summaries[session_id] = summary.strip()
        except Exception:
            pass
