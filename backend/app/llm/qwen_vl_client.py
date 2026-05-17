"""Qwen-VL multimodal client for image understanding."""
from openai import OpenAI
from backend.app.config import settings


class QwenVLClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
        )

    def describe_image(self, image_base64: str, prompt: str = None) -> str:
        """Convert image to text description for downstream RAG pipeline."""
        if prompt is None:
            prompt = "请详细描述这张图片中的商品，包括品牌、型号、外观特征、用途等。如果看不清请说明。"

        response = self.client.chat.completions.create(
            model=settings.vl_model_name,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            },
                        },
                    ],
                }
            ],
            max_tokens=512,
        )
        return response.choices[0].message.content
