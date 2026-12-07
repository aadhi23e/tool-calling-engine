
import json

import pytest

from toolcalling_engine.engine import (
    ToolExecutor,
    ToolOrchestrator,
    ToolRegistry,
)
from toolcalling_engine.tools import register_builtin_tools


class FakeProvider:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def chat(self, messages, tools):
        self.calls.append(
            {
                "messages": messages.copy(),
                "tools": tools,
            }
        )

        if not self.responses:
            raise AssertionError("Unexpected provider call.")

        return self.responses.pop(0)


def create_orchestrator(responses, max_tool_rounds=5):
    registry = ToolRegistry()
    register_builtin_tools(registry)

    executor = ToolExecutor(registry)
    provider = FakeProvider(responses)

    orchestrator = ToolOrchestrator(
        provider=provider,
        registry=registry,
        executor=executor,
        max_tool_rounds=max_tool_rounds,
    )

    return orchestrator, provider


@pytest.mark.asyncio
async def test_normal_response_without_tool_calls():
    orchestrator, provider = create_orchestrator(
        [
            {
                "message": {
                    "role": "assistant",
                    "content": "Hello! How can I help?",
                }
            }
        ]
    )

    result = await orchestrator.run(
        [{"role": "user", "content": "Hello"}]
    )

    assert result["success"] is True
    assert result["content"] == "Hello! How can I help?"
    assert result["tool_calls"] == 0
    assert len(provider.calls) == 1


@pytest.mark.asyncio
async def test_single_tool_call():
    orchestrator, provider = create_orchestrator(
        [
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "calculator",
                                "arguments": {
                                    "operation": "multiply",
                                    "a": 10,
                                    "b": 20,
                                },
                            }
                        }
                    ],
                }
            },
            {
                "message": {
                    "role": "assistant",
                    "content": "10 multiplied by 20 is 200.",
                }
            },
        ]
    )

    result = await orchestrator.run(
        [{"role": "user", "content": "Multiply 10 by 20"}]
    )

    assert result["success"] is True
    assert result["tool_calls"] == 1
    assert "200" in result["content"]
    assert len(provider.calls) == 2

    tool_message = result["messages"][2]

    assert tool_message["role"] == "tool"
    assert tool_message["tool_name"] == "calculator"

    tool_result = json.loads(tool_message["content"])
    assert tool_result["result"] == 200


@pytest.mark.asyncio
async def test_multiple_tool_calls_in_one_round():
    orchestrator, provider = create_orchestrator(
        [
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "calculator",
                                "arguments": {
                                    "operation": "add",
                                    "a": 10,
                                    "b": 5,
                                },
                            }
                        },
                        {
                            "function": {
                                "name": "search_products",
                                "arguments": {
                                    "query": "electronics",
                                },
                            }
                        },
                    ],
                }
            },
            {
                "message": {
                    "role": "assistant",
                    "content": "The calculation and search are complete.",
                }
            },
        ]
    )

    result = await orchestrator.run(
        [{"role": "user", "content": "Calculate and search"}]
    )

    assert result["success"] is True
    assert result["tool_calls"] == 2
    assert len(provider.calls) == 2

    tool_messages = [
        message
        for message in result["messages"]
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 2


@pytest.mark.asyncio
async def test_unknown_tool_returns_tool_error():
    orchestrator, _ = create_orchestrator(
        [
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "unknown_tool",
                                "arguments": {},
                            }
                        }
                    ],
                }
            },
            {
                "message": {
                    "role": "assistant",
                    "content": "I couldn't execute that tool.",
                }
            },
        ]
    )

    result = await orchestrator.run(
        [{"role": "user", "content": "Use an unknown tool"}]
    )

    tool_message = result["messages"][2]
    tool_result = json.loads(tool_message["content"])

    assert result["success"] is True
    assert tool_result["success"] is False
    assert "not registered" in tool_result["error"]


@pytest.mark.asyncio
async def test_maximum_tool_rounds():
    orchestrator, provider = create_orchestrator(
        [
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "calculator",
                                "arguments": {
                                    "operation": "add",
                                    "a": 1,
                                    "b": 2,
                                },
                            }
                        }
                    ],
                }
            },
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "calculator",
                                "arguments": {
                                    "operation": "add",
                                    "a": 3,
                                    "b": 4,
                                },
                            }
                        }
                    ],
                }
            },
        ],
        max_tool_rounds=1,
    )

    result = await orchestrator.run(
        [{"role": "user", "content": "Keep calculating"}]
    )

    assert result["success"] is False
    assert result["tool_calls"] == 1
    assert "Maximum tool-calling rounds reached" in result["error"]
    assert len(provider.calls) == 2
