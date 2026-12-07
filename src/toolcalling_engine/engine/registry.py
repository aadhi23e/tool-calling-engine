
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class RegisteredTool:
    name: str
    description: str
    parameters: dict[str, Any]
    function: Callable[..., Any]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
        function: Callable[..., Any],
    ) -> None:
        if not name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not description.strip():
            raise ValueError("Tool description cannot be empty.")

        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        tool = RegisteredTool(
            name=name,
            description=description,
            parameters=parameters,
            function=function,
        )

        self._tools[name] = tool

    def get_tool(self, name: str) -> RegisteredTool:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")

        return self._tools[name]

    def list_tools(self) -> list[RegisteredTool]:
        return list(self._tools.values())

    def has_tool(self, name: str) -> bool:
        return name in self._tools
