
import httpx


class OllamaProviderError(Exception):
    """Raised when communication with Ollama fails."""


class OllamaProvider:
    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        timeout: float = 120.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def chat(
        self,
        messages: list[dict],
        tools: list[dict],
    ) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )

                response.raise_for_status()

            data = response.json()

        except httpx.HTTPStatusError as exc:
            raise OllamaProviderError(
                f"Ollama returned HTTP {exc.response.status_code}."
            ) from exc

        except httpx.RequestError as exc:
            raise OllamaProviderError(
                f"Could not connect to Ollama at {self.base_url}."
            ) from exc

        except ValueError as exc:
            raise OllamaProviderError(
                "Ollama returned an invalid JSON response."
            ) from exc

        if not isinstance(data, dict) or not isinstance(
            data.get("message"), dict
        ):
            raise OllamaProviderError(
                "Ollama returned an unexpected response format."
            )

        return data
