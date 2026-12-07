# python -m pytest tests/test_executor.py -v
from toolcalling_engine.engine.executor import ToolExecutor
from toolcalling_engine.engine.registry import ToolRegistry
from toolcalling_engine.tools import register_builtin_tools


def create_executor() -> ToolExecutor:
    registry = ToolRegistry()
    register_builtin_tools(registry)

    return ToolExecutor(registry)


def test_calculator_execution():
    executor = create_executor()

    result = executor.execute(
        tool_name="calculator",
        arguments={
            "operation": "multiply",
            "a": 10,
            "b": 20,
        },
    )

    assert result["success"] is True
    assert result["result"] == 200


def test_weather_execution():
    executor = create_executor()

    result = executor.execute(
        tool_name="get_weather",
        arguments={
            "city": "Chennai",
        },
    )

    assert result["success"] is True
    assert result["result"]["city"] == "Chennai"
    assert result["result"]["condition"] == "Sunny"


def test_json_search_execution():
    executor = create_executor()

    result = executor.execute(
        tool_name="search_products",
        arguments={
            "query": "laptop",
        },
    )

    assert result["success"] is True
    assert len(result["result"]) == 1
    assert result["result"][0]["name"] == "Laptop"


def test_unknown_tool():
    executor = create_executor()

    result = executor.execute(
        tool_name="unknown",
        arguments={},
    )

    assert result["success"] is False
    assert "not registered" in result["error"]


def test_invalid_arguments():
    executor = create_executor()

    result = executor.execute(
        tool_name="calculator",
        arguments={
            "operation": "power",
            "a": 10,
            "b": 2,
        },
    )

    assert result["success"] is False
    assert result["error"] == "Invalid tool arguments."


def test_division_by_zero():
    executor = create_executor()

    result = executor.execute(
        tool_name="calculator",
        arguments={
            "operation": "divide",
            "a": 10,
            "b": 0,
        },
    )

    assert result["success"] is False
    assert "Division by zero" in result["error"]
