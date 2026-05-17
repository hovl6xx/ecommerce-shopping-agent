"""Pydantic schemas for API request/response."""
from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入消息")
    session_id: str = Field(default="default", description="会话ID")
    image_base64: Optional[str] = Field(default=None, description="可选：图片base64编码")


class ChatResponse(BaseModel):
    reply: str = Field(..., description="助手回复")
    products: list[dict] = Field(default_factory=list, description="关联商品列表")
    error: Optional[str] = Field(default=None, description="错误信息")


class ProductCard(BaseModel):
    id: str
    name: str
    category: str
    brand: str
    price: float
    description: str
    specifications: str = ""
    features: list[str] = Field(default_factory=list)
    image_url: str = ""
