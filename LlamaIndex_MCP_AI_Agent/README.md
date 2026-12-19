# CampusPulse AI — Autonomous LlamaIndex Agent with Dual Official MCP Servers

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LlamaIndex](https://img.shields.io/badge/Framework-LlamaIndex%20FunctionAgent-7c3aed.svg)](https://www.llamaindex.ai/)
[![MCP v2](https://img.shields.io/badge/Protocol-Official%20MCP%20v2%20(stdio)-059669.svg)](https://modelcontextprotocol.io/)
[![Google Gemini](https://img.shields.io/badge/LLM-Google%20Gemini%203--Model%20Fallback-4285F4.svg)](https://ai.google.dev/)
[![Web UI](https://img.shields.io/badge/UI-CampusPulse%20AI%20(Port%205080)-ea580c.svg)](https://flask.palletsprojects.com/)

An autonomous **Multi-Tool AI Agent** built with **LlamaIndex `FunctionAgent`**, **Google Gemini (`temperature = 0.0`)**, and **two real Model Context Protocol (MCP v2) servers** over `stdio` JSON-RPC transport. The agent dynamically orchestrates **11 live tools** across a local **SQLite Student Database**, **Real-Time Web Search & Yahoo Finance Market API**, **Google Drive & Google Docs MCP Server** (OAuth 2.0), and **Firecrawl v2 Web Scraping MCP Server** — all accessible through a clean interactive Web UI (**CampusPulse AI**) with live tool-call traces.

---

## 1. System Architecture (MCP Host, Client & Multi-Server Protocol)

```mermaid
flowchart LR
    U["User Prompt<br/>(CampusPulse AI UI)"] --> H["MCP Host & Agent Brain<br/>LlamaIndex FunctionAgent<br/>Gemini (3-Model Fallback, temp=0.0)"]

    subgraph LOCAL ["Local Function Tools (6 Tools)"]
        T1["SQLite Student DB<br/>query · stats · update · add"]
        T2["Live Web Search (ddgs)<br/>Real-time news & facts"]
        T3["Yahoo Finance API<br/>Exact live stock prices"]
    end

    subgraph MCP ["Official MCP v2 Servers (stdio JSON-RPC via BasicMCPClient + McpToolSpec)"]
        M1["MCP Server 1: Google Drive & Docs<br/>create · append · read · list<br/>(OAuth 2.0: credentials.json → token.json)"]
        M2["MCP Server 2: Firecrawl v2 Scraper<br/>firecrawl_scrape(url)<br/>(JS Rendering → Clean Markdown)"]
    end

    H <--> LOCAL
    H <--> M1
    H <--> M2
    M1 --> G["Google Cloud<br/>Drive & Docs APIs"]
    M2 --> W["Live Websites<br/>(Static & JS Pages)"]
```

---

## 2. Complete Tool Inventory (11 Autonomous Tools)

| Category | Tool Name | Protocol / Source | Capability |
| :--- | :--- | :--- | :--- |
| **Student DB** | `query_students` | Local SQLite (`students_temp.db`) | Filter students by department, status, name, or minimum GPA. |
| **Student DB** | `get_student_statistics` | Local SQLite | Compute live department counts, average GPAs, and enrollment breakdown. |
| **Student DB** | `update_student_status` | Local SQLite (Write) | Update any student's live status (`Active`, `On Leave`, `Probation`, `Graduated`). |
| **Student DB** | `add_new_student` | Local SQLite (Write) | Enroll a new student record dynamically in real time. |
| **Live Web** | `web_search` | DuckDuckGo (`ddgs`) | Fetch real-time web news and latest information beyond LLM cut-off. |
| **Live Market** | `get_stock_price` | Yahoo Finance Live API | Fetch exact real-time stock price, change %, and currency without search loops. |
| **Google MCP** | `create_google_doc` | **MCP v2 (`stdio`)** + OAuth 2.0 | Create a real Google Doc on Google Drive and return its clickable live URL. |
| **Google MCP** | `append_to_google_doc` | **MCP v2 (`stdio`)** + OAuth 2.0 | Append structured text or summaries into an existing Google Doc. |
| **Google MCP** | `read_google_doc` | **MCP v2 (`stdio`)** + OAuth 2.0 | Read full document text from any Google Doc by ID. |
| **Google MCP** | `list_drive_files` | **MCP v2 (`stdio`)** + OAuth 2.0 | List recent files and clickable links from the user's Google Drive. |
| **Firecrawl MCP** | `firecrawl_scrape` | **MCP v2 (`stdio`)** + Firecrawl v2 | Render JavaScript pages and extract clean LLM-ready Markdown from any URL. |

---

## 3. Key Engineering Highlights & Production Reliability

- **Zero Hardcoded `if/else` Routing:** `LlamaIndex FunctionAgent` automatically inspects every local Python function and dynamically discovered MCP tool (`list_tools()`) using names, type hints, and docstrings to decide which tools to chain.
- **Multi-MCP Chaining Demo (Verified Live):** In a single prompt, the agent calls **Firecrawl MCP** to scrape a live webpage → summarizes key points → calls **Google Drive & Docs MCP** to create a real Google Doc on Drive and returns the clickable link!
- **Real-World Debugging Optimization (`149s → 8.2s`):** When live testing revealed generic web search looping 14 times on real-time stock quotes, a dedicated `get_stock_price` tool + anti-loop guardrail reduced response latency from **149 seconds to 8.2 seconds** with exact live pricing.
- **3-Model Gemini Fallback Pool:** Automatically falls back across `gemini-flash-lite-latest` → `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` on transient `503`/`429`/`404` API errors.
- **Isolated OAuth 2.0 Security:** `credentials.json`, `token.json`, and `.env.local` stay strictly local (never committed to GitHub).

---

## 4. Project Structure

```text
LlamaIndex_MCP_AI_Agent/
├── README.md                            # Architecture, tools table & setup guide
├── agent.py                             # LlamaIndex FunctionAgent + BasicMCPClient + McpToolSpec
├── app.py                               # Flask backend & REST API for CampusPulse AI (Port 5080)
├── tools.py                             # 6 local tools (SQLite CRUD, web_search, Yahoo Finance)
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

## 5. Setup & How to Run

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
1. Enable **Google Drive API** and **Google Docs API** in Google Cloud Console and download your Desktop OAuth client file as `credentials.json` inside this folder.
2. Run the one-time sign-in script (creates local `token.json`):
```bash
python auth_google.py
```

### Step 4: Launch CampusPulse AI Web App
```bash
python app.py
# Open http://127.0.0.1:5080 in your browser
```
