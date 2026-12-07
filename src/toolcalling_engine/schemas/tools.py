
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ToolArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CalculatorArguments(ToolArguments):
    operation: Literal["add", "subtract", "multiply", "divide"]
    a: float
    b: float


class WeatherArguments(ToolArguments):
    city: str = Field(min_length=1, max_length=100)


class JSONSearchArguments(ToolArguments):
    query: str = Field(min_length=1, max_length=200)
