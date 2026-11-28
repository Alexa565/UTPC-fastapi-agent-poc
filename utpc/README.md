# Product Lookup & Price Check with FastAPI + UTCP v1.0

A minimal, runnable example demonstrating **Universal Tool Calling Protocol (UTCP) v1.0** with **FastAPI**, a direct **UTCP Python client**, and LLM agents (**Google Gemini** and **OpenAI**).

Instead of building a separate MCP wrapper server, the FastAPI app exposes a single `GET /utcp` discovery endpoint returning a JSON manual. UTCP clients read that manual and call `GET /products/{product_id}` directly.

## Architecture

```text
[client.py / agent_gemini.py / agent_openai.py]
   │
   ├── 1. GET http://localhost:8000/utcp ────────► [server.py (FastAPI)]
   │◄─ 2. Returns UTCP JSON Manual ──────────────────────┘
   │
   ├── 3. GET http://localhost:8000/products/P101 ► [server.py (FastAPI)]
   │◄─ 4. Returns Product JSON directly ─────────────────┘
```

## Project Files

- `server.py` — FastAPI service with `GET /utcp` (UTCP manual) and `GET /products/{product_id}`
- `client.py` — Direct UTCP client that discovers `store_api.get_product` and calls it without an LLM
- `agent_gemini.py` — Interactive chat agent using `google-genai` (`gemini-2.5-flash`) + UTCP
- `agent_openai.py` — OpenAI agent using `openai` (`gpt-4o-mini`) + UTCP
- `requirements.txt` — Python dependencies

## Setup

Install the required packages:

```bash
pip install -r requirements.txt
```

## Running the Project

### 1. Start the FastAPI + UTCP Server (Terminal 1)

```bash
uvicorn server:app --reload
```

You can also inspect the server in your browser:
- Swagger UI: `http://localhost:8000/docs`
- UTCP Manual: `http://localhost:8000/utcp`
- Product Endpoint: `http://localhost:8000/products/P101`

### 2. Run a Client (Terminal 2)

#### Direct UTCP Client (no API key required)
```bash
python client.py
```

#### Interactive Gemini Agent
PowerShell:
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
python agent_gemini.py
```

Bash:
```bash
export GEMINI_API_KEY="your-gemini-api-key"
python agent_gemini.py
```

Example prompt:
```text
You: What is the price of P101 and is P102 in stock?
```

#### OpenAI Agent
PowerShell:
```powershell
$env:OPENAI_API_KEY="your-openai-api-key"
python agent_openai.py
```

## Available Sample Products

| Product ID | Name                | Price | In Stock |
| ---------- | ------------------- | ----- | -------- |
| `P101`     | Wireless Earbuds    | 1499  | `true`   |
| `P102`     | Mechanical Keyboard | 3299  | `false`  |

