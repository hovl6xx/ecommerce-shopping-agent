"""Qwen LLM client via DashScope OpenAI-compatible API."""
from openai import OpenAI
from backend.app.config import settings


class QwenClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
        )
        self.model = settings.llm_model_name

    def chat(self, messages: list[dict], temperature: float = None) -> str:
        """Synchronous chat completion."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            stream=False,
        )
        return response.choices[0].message.content

    def chat_stream(self, messages: list[dict], temperature: float = None):
        """Streaming chat completion — yields token strings."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            stream=True,
        )
        for chunk in response:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
