# python -m uvicorn toolcalling_engine.main:app --reload --app-dir src
from fastapi import FastAPI

from toolcalling_engine.api.routes import router

app = FastAPI(
    title="Tool Calling Engine",
    description=(
        "A lightweight LLM tool-calling and execution engine."
    ),
    version="0.1.0",
)

app.include_router(router)
