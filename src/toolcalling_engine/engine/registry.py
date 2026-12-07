
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel


@dataclass
class RegisteredTool:
    name: str
    description: str
    args_schema: type[BaseModel]
    function: Callable[..., Any]

    @property
    def parameters(self) -> dict[str, Any]:
        return self.args_schema.model_json_schema()


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    def register(
        self,
        name: str,
        description: str,
        args_schema: type[BaseModel],
        function: Callable[..., Any],
    ) -> None:
        if not name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not description.strip():
            raise ValueError("Tool description cannot be empty.")

        if not isinstance(args_schema, type) or not issubclass(
            args_schema, BaseModel
        ):
            raise TypeError("args_schema must be a Pydantic model class.")

        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        self._tools[name] = RegisteredTool(
            name=name,
            description=description,
            args_schema=args_schema,
            function=function,
        )

    def get_tool(self, name: str) -> RegisteredTool:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")

        return self._tools[name]

    def list_tools(self) -> list[RegisteredTool]:
        return list(self._tools.values())

    def has_tool(self, name: str) -> bool:
        return name in self._tools
