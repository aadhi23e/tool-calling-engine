
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    success: bool
    content: str
    tool_calls: int
    error: str | None = None


class HealthResponse(BaseModel):
    status: str
    provider: str
    model: str
