
from fastapi import APIRouter, HTTPException

from toolcalling_engine.core.config import settings
from toolcalling_engine.core.dependencies import (
    get_orchestrator,
    get_provider,
    get_registry,
)
from toolcalling_engine.schemas.api import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        provider="ollama",
        model=settings.ollama_model,
    )


@router.get("/tools")
async def list_tools():
    registry = get_registry()

    return [
        {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        }
        for tool in registry.list_tools()
    ]


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    orchestrator = get_orchestrator()

    try:
        result = await orchestrator.run(
            messages=[
                {
                    "role": "user",
                    "content": request.message,
                }
            ]
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="The model provider request failed.",
        ) from exc

    return ChatResponse(
        success=result["success"],
        content=result["content"],
        tool_calls=result["tool_calls"],
        error=result["error"],
    )
