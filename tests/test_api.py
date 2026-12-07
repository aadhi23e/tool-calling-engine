
from fastapi.testclient import TestClient

from toolcalling_engine.core.dependencies import (
    get_orchestrator,
)
from toolcalling_engine.main import app


class FakeOrchestrator:
    async def run(self, messages):
        return {
            "success": True,
            "content": "125 multiplied by 8 is 1000.",
            "tool_calls": 1,
            "error": None,
        }


def override_orchestrator():
    return FakeOrchestrator()


app.dependency_overrides[get_orchestrator] = override_orchestrator

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["provider"] == "ollama"


def test_tools_endpoint():
    response = client.get("/tools")

    assert response.status_code == 200

    tools = response.json()
    tool_names = [tool["name"] for tool in tools]

    assert "calculator" in tool_names
    assert "get_weather" in tool_names
    assert "search_products" in tool_names


def test_chat_endpoint():
    response = client.post(
        "/chat",
        json={
            "message": "What is 125 multiplied by 8?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["tool_calls"] == 1
    assert "1000" in data["content"]


def test_chat_rejects_empty_message():
    response = client.post(
        "/chat",
        json={
            "message": ""
        },
    )

    assert response.status_code == 422
