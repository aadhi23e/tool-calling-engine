
from typing import Any

from pydantic import ValidationError

from toolcalling_engine.engine.registry import ToolRegistry


class ToolExecutor:
    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        # 1. Check whether the tool exists.
        try:
            tool = self.registry.get_tool(tool_name)
        except KeyError:
            return {
                "success": False,
                "tool_name": tool_name,
                "result": None,
                "error": f"Tool '{tool_name}' is not registered.",
            }

        # 2. Validate the arguments.
        try:
            validated_arguments = tool.args_schema.model_validate(
                arguments
            )
        except ValidationError as exc:
            return {
                "success": False,
                "tool_name": tool_name,
                "result": None,
                "error": "Invalid tool arguments.",
                "details": exc.errors(include_input=False),
            }

        # 3. Execute the registered function.
        try:
            result = tool.function(
                **validated_arguments.model_dump()
            )

            return {
                "success": True,
                "tool_name": tool_name,
                "result": result,
                "error": None,
            }

        except Exception as exc:
            return {
                "success": False,
                "tool_name": tool_name,
                "result": None,
                "error": str(exc),
            }
