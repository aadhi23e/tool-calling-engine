
import json
from typing import Any

from toolcalling_engine.engine.executor import ToolExecutor
from toolcalling_engine.engine.registry import ToolRegistry
from toolcalling_engine.providers.ollama import OllamaProvider


class ToolOrchestrator:
    def __init__(
        self,
        provider: OllamaProvider,
        registry: ToolRegistry,
        executor: ToolExecutor,
        max_tool_rounds: int = 5,
    ) -> None:
        if max_tool_rounds < 1:
            raise ValueError("max_tool_rounds must be at least 1.")

        self.provider = provider
        self.registry = registry
        self.executor = executor
        self.max_tool_rounds = max_tool_rounds

    def _build_tool_definitions(self) -> list[dict[str, Any]]:
        definitions = []

        for tool in self.registry.list_tools():
            definitions.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.parameters,
                    },
                }
            )

        return definitions

    
    async def run(
        self,
        messages: list[dict[str, Any]],
    ) -> dict[str, Any]:
        conversation = [message.copy() for message in messages]
        tool_definitions = self._build_tool_definitions()
        total_tool_calls = 0

        for round_index in range(self.max_tool_rounds + 1):
            response = await self.provider.chat(
                messages=conversation,
                tools=tool_definitions,
            )

            assistant_message = response["message"]
            conversation.append(assistant_message)

            tool_calls = assistant_message.get("tool_calls") or []

            # The model has finished and no longer needs tools.
            if not tool_calls:
                return {
                    "success": True,
                    "content": assistant_message.get("content", ""),
                    "tool_calls": total_tool_calls,
                    "messages": conversation,
                    "error": None,
                }

            # Allow one final model response after the last
            # permitted tool round, but don't execute more tools.
            if round_index == self.max_tool_rounds:
                return {
                    "success": False,
                    "content": "",
                    "tool_calls": total_tool_calls,
                    "messages": conversation,
                    "error": (
                        "Maximum tool-calling rounds reached. "
                        "The model did not produce a final response."
                    ),
                }

            for tool_call in tool_calls:
                function = tool_call.get("function", {})
                tool_name = function.get("name", "")
                arguments = function.get("arguments", {})

                if not isinstance(arguments, dict):
                    result = {
                        "success": False,
                        "tool_name": tool_name,
                        "result": None,
                        "error": "Tool arguments must be a JSON object.",
                    }
                else:
                    result = self.executor.execute(
                        tool_name=tool_name,
                        arguments=arguments,
                    )

                total_tool_calls += 1

                conversation.append(
                    {
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": json.dumps(result),
                    }
                )

        raise RuntimeError("Unexpected orchestrator state.")
