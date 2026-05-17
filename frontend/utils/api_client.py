"""HTTP client for backend API."""
import requests
import json
from typing import Optional


BACKEND_URL = "http://127.0.0.1:8000"


class APIClient:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url.rstrip("/")

    def health_check(self) -> Optional[dict]:
        try:
            resp = requests.get(f"{self.base_url}/api/health", timeout=5)
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return None

    def chat_sync(
        self,
        message: str,
        session_id: str = "default",
        image_base64: str = None,
    ) -> dict:
        """Phase 1: synchronous chat request."""
        try:
            payload = {
                "message": message,
                "session_id": session_id,
            }
            if image_base64:
                payload["image_base64"] = image_base64

            resp = requests.post(
                f"{self.base_url}/api/chat/sync",
                json=payload,
                timeout=60,
            )
            if resp.status_code == 200:
                return resp.json()
            return {"reply": "服务异常，请稍后再试", "products": [], "error": resp.text}
        except requests.ConnectionError:
            return {"reply": "无法连接到后端服务，请确认已启动 backend", "products": [], "error": "Connection refused"}
        except Exception as e:
            return {"reply": "请求失败，请稍后再试", "products": [], "error": str(e)}

    def chat_stream(self, message: str, session_id: str = "default", image_base64: str = None):
        """Phase 2: streaming SSE chat — yields event dicts."""
        try:
            payload = {"message": message, "session_id": session_id}
            if image_base64:
                payload["image_base64"] = image_base64
            resp = requests.post(
                f"{self.base_url}/api/chat/stream",
                json=payload,
                stream=True,
                timeout=60,
            )
            for line in resp.iter_lines():
                if line.startswith(b"data: "):
                    event = json.loads(line[6:])
                    yield event
        except Exception as e:
            yield {"type": "error", "content": str(e)}
