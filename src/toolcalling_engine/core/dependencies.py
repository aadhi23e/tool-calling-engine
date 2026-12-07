
from functools import lru_cache

from toolcalling_engine.core.config import settings
from toolcalling_engine.engine import (
    ToolExecutor,
    ToolOrchestrator,
    ToolRegistry,
)
from toolcalling_engine.providers import OllamaProvider
from toolcalling_engine.tools import register_builtin_tools


@lru_cache
def get_registry() -> ToolRegistry:
    registry = ToolRegistry()
    register_builtin_tools(registry)
    return registry


@lru_cache
def get_provider() -> OllamaProvider:
    return OllamaProvider(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
    )


@lru_cache
def get_executor() -> ToolExecutor:
    return ToolExecutor(get_registry())


@lru_cache
def get_orchestrator() -> ToolOrchestrator:
    return ToolOrchestrator(
        provider=get_provider(),
        registry=get_registry(),
        executor=get_executor(),
    )
