# python -m pytest tests/test_schemas.py -v
import pytest
from pydantic import ValidationError

from toolcalling_engine.schemas.tools import (
    CalculatorArguments,
    WeatherArguments,
    JSONSearchArguments,
)


def test_valid_calculator_arguments():
    arguments = CalculatorArguments(
        operation="multiply",
        a=10,
        b=20,
    )

    assert arguments.operation == "multiply"
    assert arguments.a == 10
    assert arguments.b == 20


def test_invalid_calculator_operation():
    with pytest.raises(ValidationError):
        CalculatorArguments(
            operation="power",
            a=10,
            b=2,
        )


def test_missing_calculator_argument():
    with pytest.raises(ValidationError):
        CalculatorArguments(
            operation="add",
            a=10,
        )


def test_unexpected_calculator_argument():
    with pytest.raises(ValidationError):
        CalculatorArguments(
            operation="add",
            a=10,
            b=20,
            admin=True,
        )


def test_valid_weather_arguments():
    arguments = WeatherArguments(city="Chennai")

    assert arguments.city == "Chennai"


def test_empty_weather_city():
    with pytest.raises(ValidationError):
        WeatherArguments(city="")


def test_valid_json_search_arguments():
    arguments = JSONSearchArguments(query="laptop")

    assert arguments.query == "laptop"


def test_empty_json_search_query():
    with pytest.raises(ValidationError):
        JSONSearchArguments(query="")
