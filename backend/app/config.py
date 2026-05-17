"""Application configuration via environment variables."""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    dashscope_api_key: str = os.getenv("DASHSCOPE_API_KEY", "")
    dashscope_base_url: str = os.getenv(
        "DASHSCOPE_BASE_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    llm_model_name: str = os.getenv("LLM_MODEL_NAME", "qwen-turbo")
    vl_model_name: str = os.getenv("VL_MODEL_NAME", "qwen-vl-max")
    embedding_model_name: str = os.getenv("EMBEDDING_MODEL_NAME", "text-embedding-v3")
    chroma_persist_dir: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "chroma_db",
    )
    product_data_path: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data", "raw", "products.json",
    )
    llm_temperature: float = 0.7
    llm_max_tokens: int = 2048
    retrieval_top_k: int = 5
    rerank_top_n: int = 3

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
