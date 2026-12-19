r"""
MCP-Powered Multi-Tool AI Agent (G:\AI_Agent_Project\agent.py)
Powered by LlamaIndex FunctionAgent + Google Gemini API (temperature=0.0):
  - MCP Server 1: Google Drive & Google Docs MCP (`mcp_servers/google_drive_docs_mcp.py`)
      -> create_google_doc, append_to_google_doc, read_google_doc, list_drive_files
  - MCP Server 2: Firecrawl Web Scraping MCP (`mcp_servers/firecrawl_mcp.py`)
      -> firecrawl_scrape(url)
  - Local Tools: Live Web Search (`ddgs`), Live Stock Price (`get_stock_price`),
      & Temporary SQLite Student Database (`query_students`, `get_student_statistics`,
      `update_student_status`, `add_new_student`)

Run in VS Code / PowerShell:
    python G:\AI_Agent_Project\agent.py
"""

import asyncio
import os
import sys
import time
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv
from llama_index.core.agent.workflow import FunctionAgent, ToolCall, ToolCallResult
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.tools.mcp import BasicMCPClient, McpToolSpec

from student_db import init_db
from tools import (
    LAST_TOOL_CALLS,
    add_new_student,
    clear_tool_trace,
    get_stock_price,
    get_student_statistics,
    query_students,
    update_student_status,
    web_search,
)


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env.local")
load_dotenv()
init_db()

_gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
if _gemini_key and "," in _gemini_key:
    _gemini_key = _gemini_key.split(",")[0].strip()

if not _gemini_key:
    raise RuntimeError("GEMINI_API_KEY is not set in environment variables or .env!")


async def _load_mcp_tools() -> List:
    """Connect to our official stdio MCP servers via LlamaIndex BasicMCPClient + McpToolSpec."""
    mcp_tools = []
    server_scripts = [
        ("Google Drive & Docs MCP", BASE_DIR / "mcp_servers" / "google_drive_docs_mcp.py"),
        ("Firecrawl MCP", BASE_DIR / "mcp_servers" / "firecrawl_mcp.py"),
    ]
    for label, script_path in server_scripts:
        if not script_path.exists():
            continue
        client = BasicMCPClient(sys.executable, args=[str(script_path)])
        spec = McpToolSpec(client=client)
        tools = await spec.to_tool_list_async()
        print(f"  [MCP CONNECTED] {label}: {[t.metadata.name for t in tools]}")
        mcp_tools.extend(tools)
    return mcp_tools


async def ask_agent_async(question: str) -> Dict:
    clear_tool_trace()
    t0 = time.perf_counter()

    mcp_tools = await _load_mcp_tools()
    all_tools = [
        web_search,
        get_stock_price,
        query_students,
        get_student_statistics,
        update_student_status,
        add_new_student,
        *mcp_tools,
    ]

    model_pool = [
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
    ]
    last_exc = None
    response = None

    for model_name in model_pool:
        try:
            clear_tool_trace()
            llm = GoogleGenAI(
                model=model_name,
                api_key=_gemini_key,
                temperature=0.0,
            )

            agent = FunctionAgent(
                tools=all_tools,
                llm=llm,
                system_prompt=(
                    "You are CampusPulse AI — an autonomous MCP-powered University & Live-Web AI Agent.\n"
                    "You have access to:\n"
                    "1. Google Drive & Google Docs MCP Tools (`create_google_doc`, `append_to_google_doc`, "
                    "`read_google_doc`, `list_drive_files`) — Use these whenever the user wants to create a Google Doc, "
                    "write/add/save data to Google Drive, read a doc, or list Drive files. Always include the clickable Google Doc URL in your answer!\n"
                    "2. Firecrawl MCP Tool (`firecrawl_scrape`) — Use this whenever the user provides a specific webpage URL "
                    "to scrape or extract clean Markdown content from.\n"
                    "3. Live Stock/Crypto Price (`get_stock_price`) — ALWAYS use this for exact live stock/crypto prices.\n"
                    "4. Live Web Search (`web_search`) — Use for latest general news/facts (max 1–2 calls, never loop!).\n"
                    "5. Temporary Student Database (`query_students`, `get_student_statistics`, `update_student_status`, "
                    "`add_new_student`) — Use for all student records, departments, statuses, and GPAs.\n"
                    "You can seamlessly chain multiple tools (e.g., query Student DB or scrape via Firecrawl MCP -> "
                    "then create a Google Doc via Google Drive MCP!). Format answers cleanly with Markdown headings, bold labels, bullet points, and clickable links."
                ),
            )

            handler = agent.run(user_msg=question)
            async for ev in handler.stream_events():
                if isinstance(ev, ToolCall):
                    tname = ev.tool_name
                    if tname in ("create_google_doc", "append_to_google_doc", "read_google_doc", "list_drive_files", "firecrawl_scrape"):
                        LAST_TOOL_CALLS.append(
                            {
                                "tool": f"MCP:{tname}",
                                "args": ev.tool_kwargs,
                                "preview": "Executed via MCP Server",
                            }
                        )
                elif isinstance(ev, ToolCallResult):
                    tname = ev.tool_name
                    if tname in ("create_google_doc", "append_to_google_doc", "read_google_doc", "list_drive_files", "firecrawl_scrape"):
                        for item in reversed(LAST_TOOL_CALLS):
                            if item["tool"] == f"MCP:{tname}" and item["preview"] == "Executed via MCP Server":
                                item["preview"] = str(ev.tool_output)[:80].replace("\n", " ")
                                break

            response = await handler
            break
        except Exception as exc:
            last_exc = exc
            err_str = str(exc)
            if any(code in err_str for code in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "404", "NOT_FOUND")):
                print(f"  [FALLBACK] {model_name} unavailable ({err_str[:60]}), trying next Gemini model...")
                await asyncio.sleep(1.0)
                continue
            raise

    if response is None:
        raise last_exc or RuntimeError("All Gemini models temporarily unavailable.")
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "question": question,
        "answer": str(response),
        "tools_used": list(LAST_TOOL_CALLS),
        "latency_ms": elapsed_ms,
    }


def ask_agent(question: str) -> Dict:
    return asyncio.run(ask_agent_async(question))


if __name__ == "__main__":
    print("=" * 74)
    print("  MCP-Powered AI Agent (Google Drive/Docs MCP + Firecrawl MCP + Student DB)")
    print("  Type 'exit' to quit.")
    print("=" * 74)
    while True:
        q = input("\nYou: ").strip()
        if not q or q.lower() in ("exit", "quit"):
            break
        res = ask_agent(q)
        print(f"\nAgent ({res['latency_ms']} ms):\n{res['answer']}\n")
