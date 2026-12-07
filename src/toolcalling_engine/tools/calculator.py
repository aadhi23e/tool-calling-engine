
from toolcalling_engine.schemas.tools import CalculatorArguments


def calculator(
    operation: str,
    a: float,
    b: float,
) -> float:
    arguments = CalculatorArguments(
        operation=operation,
        a=a,
        b=b,
    )

    if arguments.operation == "add":
        return arguments.a + arguments.b

    if arguments.operation == "subtract":
        return arguments.a - arguments.b

    if arguments.operation == "multiply":
        return arguments.a * arguments.b

    if arguments.operation == "divide":
        if arguments.b == 0:
            raise ValueError("Division by zero is not allowed.")

        return arguments.a / arguments.b

    raise ValueError("Unsupported calculator operation.")
