
import httpx
import pytest
import json

from toolcalling_engine.providers.ollama import (
    OllamaProvider,
    OllamaProviderError,
)


def mock_async_client(monkeypatch, handler):
    transport = httpx.MockTransport(handler)
    real_async_client = httpx.AsyncClient

    monkeypatch.setattr(
        "toolcalling_engine.providers.ollama.httpx.AsyncClient",
        lambda timeout: real_async_client(
            transport=transport,
            timeout=timeout,
        ),
    )


@pytest.mark.asyncio
async def test_chat_sends_correct_request(monkeypatch):
    captured = {}

    def handler(request):
        captured["url"] = str(request.url)
        captured["payload"] = json.loads(request.content)

        return httpx.Response(
            200,
            json={
                "message": {
                    "role": "assistant",
                    "content": "Hello!",
                }
            },
        )

    mock_async_client(monkeypatch, handler)

    provider = OllamaProvider(
        model="llama3.2:3b",
        base_url="http://localhost:11434",
    )

    result = await provider.chat(
        messages=[{"role": "user", "content": "Hello"}],
        tools=[],
    )

    assert result["message"]["content"] == "Hello!"
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["payload"]["model"] == "llama3.2:3b"
    assert captured["payload"]["stream"] is False
    assert captured["payload"]["tools"] == []


@pytest.mark.asyncio
async def test_chat_handles_http_error(monkeypatch):
    def handler(request):
        return httpx.Response(500, json={"error": "Internal error"})

    mock_async_client(monkeypatch, handler)

    provider = OllamaProvider(model="llama3.2:3b")

    with pytest.raises(OllamaProviderError, match="HTTP 500"):
        await provider.chat(
            messages=[],
            tools=[],
        )


@pytest.mark.asyncio
async def test_chat_handles_connection_error(monkeypatch):
    def handler(request):
        raise httpx.ConnectError(
            "Connection refused",
            request=request,
        )

    mock_async_client(monkeypatch, handler)

    provider = OllamaProvider(model="llama3.2:3b")

    with pytest.raises(OllamaProviderError, match="Could not connect"):
        await provider.chat(
            messages=[],
            tools=[],
        )


@pytest.mark.asyncio
async def test_chat_handles_invalid_json(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            text="This is not JSON",
        )

    mock_async_client(monkeypatch, handler)

    provider = OllamaProvider(model="llama3.2:3b")

    with pytest.raises(OllamaProviderError, match="invalid JSON"):
        await provider.chat(
            messages=[],
            tools=[],
        )


@pytest.mark.asyncio
async def test_chat_rejects_unexpected_response(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"unexpected": "response"},
        )

    mock_async_client(monkeypatch, handler)

    provider = OllamaProvider(model="llama3.2:3b")

    with pytest.raises(OllamaProviderError, match="unexpected response"):
        await provider.chat(
            messages=[],
            tools=[],
        )
