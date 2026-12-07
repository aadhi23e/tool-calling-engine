
import asyncio
import os

from dotenv import load_dotenv

from toolcalling_engine.engine import (
    ToolExecutor,
    ToolOrchestrator,
    ToolRegistry,
)
from toolcalling_engine.providers import OllamaProvider
from toolcalling_engine.tools import register_builtin_tools


async def main() -> None:
    load_dotenv()

    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    base_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )

    # 1. Register the available tools.
    registry = ToolRegistry()
    register_builtin_tools(registry)

    # 2. Create the controlled executor.
    executor = ToolExecutor(registry)

    # 3. Connect to Ollama.
    provider = OllamaProvider(
        model=model,
        base_url=base_url,
    )

    # 4. Connect everything through the orchestrator.
    orchestrator = ToolOrchestrator(
        provider=provider,
        registry=registry,
        executor=executor,
    )

    messages = [
        {
            "role": "user",
            "content": (
                "What is 125 multiplied by 8? "
                "Use the calculator tool."
            ),
        }
    ]

    result = await orchestrator.run(messages)

    print("\n--- Tool Calling Result ---")
    print("Success:", result["success"])
    print("Tool calls:", result["tool_calls"])
    print("Response:", result["content"])

    if result["error"]:
        print("Error:", result["error"])


if __name__ == "__main__":
    asyncio.run(main())
