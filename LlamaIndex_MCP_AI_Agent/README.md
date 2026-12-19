# CampusPulse AI — Autonomous LlamaIndex Agent Evolved with Official MCP Servers

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LlamaIndex](https://img.shields.io/badge/Framework-LlamaIndex%20FunctionAgent-7c3aed.svg)](https://www.llamaindex.ai/)
[![MCP v2](https://img.shields.io/badge/Protocol-Official%20MCP%20v2%20(stdio)-059669.svg)](https://modelcontextprotocol.io/)
[![Google Gemini](https://img.shields.io/badge/LLM-Google%20Gemini%20(3--Model%20Fallback)-4285F4.svg)](https://ai.google.dev/)
[![Web UI](https://img.shields.io/badge/UI-CampusPulse%20AI%20(Port%205080)-ea580c.svg)](https://flask.palletsprojects.com/)

**CampusPulse AI** is an autonomous **Multi-Tool AI Agent** built in **two structured engineering phases**:
1. **Phase 1 — Simple Tool-Calling AI Agent:** Autonomous reasoning over local Python tools (SQLite Student Database CRUD, Live Web Search, and Real-Time Yahoo Finance Stock API) using **LlamaIndex `FunctionAgent` + Google Gemini (`temperature = 0.0`)**.
2. **Phase 2 — Model Context Protocol (MCP v2) Upgrade:** Extending the agent with **two independent `stdio` JSON-RPC MCP Servers** (**Google Drive & Docs OAuth 2.0 MCP** + **Firecrawl v2 Web Scraping MCP**) so the agent can scrape live JS websites and create real Google Docs on Google Drive in a single prompt!

---

## Phase 1: Simple Tool-Calling AI Agent (Local Tools)

### 1.1 Animated Architecture Diagram — Phase 1

![Phase 1 Simple Tool-Calling AI Agent Architecture](assets/phase1_simple_agent_architecture.svg)

### 1.2 How Phase 1 Works (Step-by-Step)

1. **User Prompt (`CampusPulse AI` UI):** The user asks a natural-language question — e.g., *"Show all active AI students and check Apple's exact live stock price."*
2. **Autonomous Planning (`LlamaIndex FunctionAgent`):** There are **zero hardcoded `if/else` rules**. LlamaIndex passes every Python tool's **function name, type hints (`min_gpa: float`, `ticker: str`), and docstring** to Google Gemini (`temperature = 0.0`).
3. **Structured Action (JSON Tool Call):** Gemini reasons about what data is missing and emits a structured tool call with exact arguments (e.g., `query_students(department="AI", status="Active")`).
4. **Observation Loop (Multi-Tool Chaining):** The Python tool executes against the real SQLite DB or live internet, returns the real observation to Gemini, and the agent loops until every part of the user's request is answered.
5. **Grounded Final Answer + Live Trace:** The UI renders clean formatted Markdown along with clickable tool-call trace badges showing every tool executed and its latency.

### 1.3 Everything Used in Phase 1 (Tech Stack & 6 Local Tools)

| Component / Tool | Library / API | Role & Capability |
| :--- | :--- | :--- |
| **Agent Orchestrator** | `llama-index-core` (`FunctionAgent`) | Manages the Thought → Action → Observation loop and multi-tool chaining. |
| **LLM Brain** | `GoogleGenAI` (`temperature = 0.0`) | 3-Model Gemini Fallback Pool (`gemini-flash-lite-latest` → `3.5-flash-lite` → `3.1-flash-lite`) to prevent `503`/`429`/`404` failures. |
| `query_students` | Local SQLite (`students_temp.db`) | Search & filter university students by name, department, status, or minimum GPA. |
| `get_student_statistics` | Local SQLite | Compute live department headcounts, average GPAs, and status distribution. |
| `update_student_status` | Local SQLite *(Write)* | Modify a student's live status (`Active`, `On Leave`, `Probation`, `Graduated`). |
| `add_new_student` | Local SQLite *(Write)* | Dynamically enroll a new student record into the database in real time. |
| `web_search` | DuckDuckGo (`ddgs`) | Fetch real-time web news and latest information beyond the LLM training cut-off. |
| `get_stock_price` | Yahoo Finance Live API | Fetch exact real-time stock price, change %, and currency without web-search retries. |

> **Real-World Debugging Win (`149s → 8.2s`):** During live testing, asking for Apple's exact stock price caused generic `web_search` to loop 14 times (`149s`) without an exact quote. Adding a dedicated `get_stock_price` tool + an anti-loop guardrail dropped latency to **8.2 seconds** with exact live pricing!

---

## Phase 2: Upgrading to MCP (Model Context Protocol)

### 2.1 Why Did We Use MCP Instead of Adding More Local Python Functions?

| Limitation of Phase 1 (Local Hardcoded Tools) | How MCP Solves It ("Universal USB-C Port for AI Agents") |
| :--- | :--- |
| **`M × N` Integration Mess:** Connecting 5 AI apps (LlamaIndex, LangChain, Claude, Cursor, VS Code) to 5 external services required `25` custom integrations. | **`M + N` Universal Standard:** Build **1 MCP Server** per service — any MCP-compatible client connects plug-and-play over standardized **JSON-RPC 2.0**! |
| **Tightly Coupled Code & Secrets:** APIs and OAuth tokens lived inside the main agent codebase; any API change broke the agent. | **Decoupled Servers & Isolated Auth:** Each MCP server runs as an independent process (`stdio`), keeping OAuth 2.0 tokens (`credentials.json` → `token.json`) and API keys cleanly isolated. |
| **Manual Tool Registration:** Every new tool had to be manually imported and wired into the agent. | **Auto Tool Discovery (`list_tools`):** On startup, `BasicMCPClient` + `McpToolSpec` automatically discovers all tools, schemas, and docstrings from every connected MCP server. |

### 2.2 Animated Architecture Diagram — Phase 2 (MCP Host, Client & Multi-Server Protocol)

![Phase 2 MCP Architecture Diagram](assets/phase2_mcp_agent_architecture.svg)

### 2.3 Detailed Working of MCP in This Project (End-to-End Flow)

1. **Subprocess Handshake (`stdio` Transport):** When `agent.py` starts, LlamaIndex's `BasicMCPClient` launches our two official `mcp` v2 (`MCPServer`) scripts as isolated local subprocesses communicating over standard input/output (`stdio`) using **JSON-RPC 2.0**.
2. **Dynamic Tool Discovery (`list_tools`):** `McpToolSpec(client).to_tool_list_async()` queries both MCP servers and automatically loads all **5 MCP tools** alongside our **6 Phase-1 local tools** (11 total tools in one unified agent!).
3. **LLM Autonomous Selection:** When the user gives a complex cross-service prompt, Gemini inspects all 11 tool schemas and decides the exact execution sequence.
4. **JSON-RPC Tool Execution (`call_tool`):**
   - **Example Live Multi-MCP Chain:** *"Use Firecrawl MCP to scrape Wikipedia's MCP page, summarize it in 4 bullets, and save it into a new Google Doc."*
   - **Hop 1 (Firecrawl MCP):** Client sends JSON-RPC `call_tool("firecrawl_scrape", {"url": "..."})` → `firecrawl_mcp.py` calls Firecrawl `/v2/scrape` API → renders JS and returns clean Markdown.
   - **Hop 2 (Gemini Reasoning):** Agent Brain synthesizes the scraped Markdown into 4 crisp bullet points.
   - **Hop 3 (Google Drive & Docs MCP):** Client sends JSON-RPC `call_tool("create_google_doc", {"title": "...", "content": "..."})` → `google_drive_docs_mcp.py` authenticates via local OAuth 2.0 `token.json` → creates a real Google Doc on Google Drive and returns the **clickable live URL**!

### 2.4 Official MCP v2 Servers & Tools Added in Phase 2

| MCP Server | File | Protocol & Auth | Exposed MCP Tools |
| :--- | :--- | :--- | :--- |
| **Google Drive & Docs MCP** | `mcp_servers/google_drive_docs_mcp.py` | Official `mcp` v2 (`stdio`) + Google OAuth 2.0 | `create_google_doc`, `append_to_google_doc`, `read_google_doc`, `list_drive_files` |
| **Firecrawl v2 Scraper MCP** | `mcp_servers/firecrawl_mcp.py` | Official `mcp` v2 (`stdio`) + Firecrawl v2 API Key | `firecrawl_scrape(url)` *(JS rendering → LLM-ready Markdown)* |

---

## 3. Project Folder Structure

```text
LlamaIndex_MCP_AI_Agent/
├── README.md                            # 2-Phase architecture, animated diagrams & setup guide
├── assets/
│   ├── phase1_simple_agent_architecture.svg  # Animated Phase 1 Local Tool-Calling Agent diagram
│   └── phase2_mcp_agent_architecture.svg     # Animated Phase 2 MCP Host/Client/Server diagram
├── agent.py                             # LlamaIndex FunctionAgent + BasicMCPClient + McpToolSpec
├── app.py                               # Flask backend & REST API for CampusPulse AI (Port 5080)
├── tools.py                             # 6 Phase-1 local tools (SQLite CRUD, web_search, Yahoo Finance)
├── student_db.py                        # Auto-seeded temporary SQLite student database (15 records)
├── auth_google.py                       # One-time Google OAuth 2.0 browser sign-in helper
├── mcp_servers/
│   ├── google_drive_docs_mcp.py         # Official mcp v2 stdio server (Google Drive & Docs APIs)
│   └── firecrawl_mcp.py                 # Official mcp v2 stdio server (Firecrawl v2 /scrape API)
├── templates/
│   └── agent_ui.html                    # CampusPulse AI UI (Markdown renderer, Live DB, 1-click demos)
├── launch_agent.bat                     # One-click Windows launcher
├── requirements.txt                     # Python dependencies
└── .env.example                         # Environment variable template (no real keys!)
```

---

## 4. Setup & How to Run

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment Keys
Copy `.env.example` to `.env.local` and set your keys:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_api_key_here
```

### Step 3: Authorize Google Drive & Docs (One-Time OAuth)
1. Enable **Google Drive API** and **Google Docs API** in Google Cloud Console and download your Desktop OAuth client JSON as `credentials.json` inside this folder.
2. Run the one-time sign-in helper (saves local `token.json`):
```bash
python auth_google.py
```

### Step 4: Launch CampusPulse AI Web App
```bash
python app.py
# Open http://127.0.0.1:5080 in your browser
```
