
import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    ollama_base_url: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )

    ollama_model: str = os.getenv(
        "OLLAMA_MODEL",
        "llama3.2:3b",
    )


settings = Settings()
