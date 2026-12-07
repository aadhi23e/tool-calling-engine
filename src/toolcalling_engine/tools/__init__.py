
from toolcalling_engine.engine.registry import ToolRegistry
from toolcalling_engine.schemas.tools import (
    CalculatorArguments,
    JSONSearchArguments,
    WeatherArguments,
)
from toolcalling_engine.tools.calculator import calculator
from toolcalling_engine.tools.json_search import search_products
from toolcalling_engine.tools.weather import get_weather


def register_builtin_tools(registry: ToolRegistry) -> None:
    registry.register(
        name="calculator",
        description="Perform basic arithmetic operations.",
        args_schema=CalculatorArguments,
        function=calculator,
    )

    registry.register(
        name="get_weather",
        description="Get mock weather information for a city.",
        args_schema=WeatherArguments,
        function=get_weather,
    )

    registry.register(
        name="search_products",
        description="Search products in a predefined dataset.",
        args_schema=JSONSearchArguments,
        function=search_products,
    )
