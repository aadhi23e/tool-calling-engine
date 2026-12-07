# Tool Calling Engine — Dynamic LLM Tool Execution

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![Tests](https://img.shields.io/badge/Tests-28%20Passing-success)
![License](https://img.shields.io/badge/License-MIT-green)

A lightweight Python-based tool-calling engine that enables Large Language Models (LLMs) to dynamically select, validate, and execute registered tools through controlled function execution.

Built to explore the engineering principles behind LLM tool calling, function execution, provider integration, and AI agent orchestration.

---

## Overview

Large Language Models can generate text, but interacting with external functionality requires an execution layer.

This project implements that layer.

The engine connects an LLM to a collection of registered Python functions. The model receives available tool definitions, decides which tool to call, and generates the required arguments.

The application then:

1. Identifies the requested tool.
2. Validates its arguments using Pydantic.
3. Executes the registered function.
4. Returns the result to the model.
5. Allows the model to generate a final response.

The engine uses Ollama for local model inference and FastAPI to expose its functionality through HTTP endpoints.

## Features

- Dynamic tool registration.
- Automatic JSON Schema generation from Pydantic models.
- Tool argument validation.
- Controlled function execution.
- Native Ollama tool-calling integration.
- Multi-tool execution within a model response.
- Iterative tool-calling orchestration.
- Configurable maximum tool-calling rounds.
- FastAPI endpoints.
- Centralized environment configuration.
- Automated testing with mocked dependencies.

## Architecture

The application separates model inference, tool management, execution, and API responsibilities.

### High-level architecture

```mermaid
flowchart TD
    A[User Request] --> B[FastAPI]
    B --> C[Tool Orchestrator]

    C --> D[Ollama Provider]
    D --> E[Ollama / LLM]

    E -->|Tool Call| D
    D --> C

    C --> F[Tool Registry]
    F --> G[Tool Executor]

    G --> H[Pydantic Validation]
    H --> I[Registered Python Function]

    I --> G
    G --> C

    C -->|Tool Result| D
    D -->|Final Response| C

    C --> B
    B --> J[User Response]
```

### Tool-calling workflow

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant O as Orchestrator
    participant LLM as Ollama
    participant E as Tool Executor

    U->>API: Send message
    API->>O: Run conversation
    O->>LLM: Messages + tool definitions
    LLM-->>O: Structured tool call
    O->>E: Tool name + arguments
    E->>E: Validate arguments
    E->>E: Execute registered function
    E-->>O: Tool result
    O->>LLM: Assistant tool call + tool result
    LLM-->>O: Final response
    O-->>API: Completed result
    API-->>U: Response
```

### Core components

| Component | Responsibility |
|---|---|
| Tool Registry | Stores and manages registered tools |
| Tool Schemas | Defines and validates tool arguments |
| Tool Executor | Executes registered functions |
| Ollama Provider | Communicates with the Ollama API |
| Tool Orchestrator | Coordinates the model and tool execution cycle |
| FastAPI | Exposes the engine through HTTP |
| Configuration | Manages environment-based settings |

## How Tool Calling Works

This project uses Ollama's native tool-calling interface.

The application provides tool definitions separately from the conversation:

```python
response = await provider.chat(
    messages=conversation,
    tools=tool_definitions,
)
```

The model receives the available function descriptions and parameter schemas.

When it decides to use a tool, Ollama returns a structured response containing `message.tool_calls`.

Example:

```json
{
  "role": "assistant",
  "content": "",
  "tool_calls": [
    {
      "function": {
        "name": "calculator",
        "arguments": {
          "operation": "multiply",
          "a": 10,
          "b": 20
        }
      }
    }
  ]
}
```

The orchestrator passes this request to the executor.

The executor validates the arguments and invokes the registered function.

The result is then sent back to Ollama, allowing the model to generate its final response.

**Important:** The LLM proposes tool calls, but the application controls which functions can actually execute.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core application |
| FastAPI | REST API |
| Pydantic v2 | Schema definition and validation |
| HTTPX | Asynchronous HTTP communication |
| Ollama | Local LLM inference |
| Pytest | Automated testing |
| pytest-asyncio | Asynchronous tests |
| Ruff | Linting and code quality |
| python-dotenv | Environment configuration |

## Project Structure

```text
tool-calling-engine/
│
├── src/
│   └── toolcalling_engine/
│       ├── api/
│       │   └── routes.py
│       │
│       ├── core/
│       │   ├── config.py
│       │   └── dependencies.py
│       │
│       ├── engine/
│       │   ├── registry.py
│       │   ├── executor.py
│       │   └── orchestrator.py
│       │
│       ├── providers/
│       │   └── ollama.py
│       │
│       ├── schemas/
│       │   ├── tools.py
│       │   └── api.py
│       │
│       ├── tools/
│       │   ├── calculator.py
│       │   ├── weather.py
│       │   └── json_search.py
│       │
│       └── main.py
│
├── examples/
│   └── ollama_demo.py
│
├── tests/
│   ├── test_schemas.py
│   ├── test_executor.py
│   ├── test_api.py
│   ├── test_ollama_provider.py
│   └── test_orchestrator.py
│
├── docs/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12+
- Git
- Ollama installed
- A model with tool-calling support

### 1. Clone the repository

```bash
git clone https://github.com/aadhi23e/tool-calling-engine.git

cd tool-calling-engine
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -e ".[dev]"
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
```

The model shown is an example. Use a model available in your Ollama installation that supports tool calling.

### 5. Start Ollama

Check installed models:

```bash
ollama list
```

Download a model if necessary:

```bash
ollama pull llama3.2:3b
```

Make sure the Ollama service is running.

### 6. Start the API

```bash
uvicorn toolcalling_engine.main:app --reload --app-dir src
```

The application will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## API Endpoints

### Health Check

`GET /health`

Checks whether the application is running and reports its configured provider and model.

Example response:

```json
{
  "status": "ok",
  "provider": "ollama",
  "model": "llama3.2:3b"
}
```

### List Available Tools

`GET /tools`

Returns registered tools and their automatically generated parameter schemas.

Example:

```json
[
  {
    "name": "calculator",
    "description": "Perform basic arithmetic operations.",
    "parameters": {
      "type": "object"
    }
  }
]
```

The actual response includes the complete generated JSON Schema.

### Chat

`POST /chat`

Sends a message through the LLM and tool-calling workflow.

Example request:

```json
{
  "message": "What is 125 multiplied by 8? Use the calculator."
}
```

Example response:

```json
{
  "success": true,
  "content": "125 multiplied by 8 is 1000.",
  "tool_calls": 1,
  "error": null
}
```

## Built-in Tools

The project currently includes three example tools.

| Tool | Description |
|---|---|
| `calculator` | Performs addition, subtraction, multiplication, and division |
| `get_weather` | Returns mock weather information for supported cities |
| `search_products` | Searches a predefined product dataset |

### Calculator

Supported operations:

- Addition
- Subtraction
- Multiplication
- Division

Division by zero is rejected.

### Weather

Returns predefined weather information for:

- Chennai
- Mumbai
- Delhi

This is mock data and does not connect to a real weather service.

### Product Search

Searches a predefined collection of products by name or category.

## Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

Run linting:

```bash
ruff check src tests examples
```

### Test Coverage Areas

- Tool registration and duplicate protection.
- Tool schema validation.
- Invalid and missing arguments.
- Controlled tool execution.
- Unknown tool handling.
- Ollama request construction.
- HTTP and connection error handling.
- API endpoint behavior.
- Single and multiple tool calls.
- Tool result handling.
- Maximum tool-calling rounds.

The provider and orchestrator tests use mocked dependencies, so the complete test suite does not require a running Ollama server.

**Current test suite: 28 passing tests.**

## Security Considerations

The engine follows a controlled execution approach.

- Only registered tools can be executed.
- Tool arguments are validated using Pydantic.
- Unexpected arguments are rejected.
- Division by zero is handled.
- Tool execution errors are returned as structured results.
- Arbitrary Python execution is not supported.
- Shell command execution is not supported.
- Tool-calling rounds are limited to prevent uncontrolled loops.

The LLM does not directly execute application code. It requests an operation, and the application validates and executes it.

## Current Limitations

This project is intentionally focused on the core tool-calling workflow.

Current limitations include:

- Ollama is the only implemented model provider.
- Weather information uses predefined mock data.
- Product search uses a static dataset.
- Conversations are not persisted.
- Authentication and authorization are not implemented.
- Tool execution is synchronous within the orchestration workflow.
- No streaming responses are implemented.

## Future Improvements

Potential extensions include:

- Additional LLM provider adapters.
- Streaming model responses.
- Dynamic tool registration through APIs.
- Conversation history management.
- Persistent storage.
- Tool execution timeouts.
- More advanced tool error handling.
- Tool execution permissions.
- Parallel execution of independent tool calls.

These are possible future extensions, not features currently implemented.

## Learning Outcomes

This project explores several important AI engineering concepts:

- LLM tool calling and function calling.
- Model-provider integration.
- Dynamic tool registration.
- JSON Schema generation.
- Pydantic validation.
- Controlled function execution.
- AI orchestration.
- Asynchronous Python programming.
- REST API development.
- Mock-based automated testing.
- Separation of application responsibilities.

## License

This project is licensed under the MIT License.
