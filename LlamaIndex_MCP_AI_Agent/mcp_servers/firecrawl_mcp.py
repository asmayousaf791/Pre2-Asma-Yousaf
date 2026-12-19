"""
Official MCP Server for Firecrawl Web Scraping (stdio transport via FastMCP).
Exposes standardized MCP tools to any MCP Client (e.g., LlamaIndex McpToolSpec):
  - firecrawl_scrape(url): Scrapes any webpage into clean LLM-ready Markdown via Firecrawl API.
"""

import json
import os
from pathlib import Path

import requests
from mcp.server.mcpserver import MCPServer


PROJECT_DIR = Path(__file__).resolve().parent.parent
mcp = MCPServer("firecrawl-mcp")


def _get_firecrawl_key() -> str:
    key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    if not key:
        env_local = PROJECT_DIR / ".env.local"
        if env_local.exists():
            for line in env_local.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("FIRECRAWL_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not key:
        raise RuntimeError("FIRECRAWL_API_KEY is not configured!")
    return key


@mcp.tool()
def firecrawl_scrape(url: str) -> str:
    """
    Scrape any website URL using Firecrawl API and return clean, structured Markdown content
    (works on both static and JavaScript-rendered websites). Use this whenever the user gives
    a specific webpage URL to scrape, read, or extract data from.
    """
    api_key = _get_firecrawl_key()
    resp = requests.post(
        "https://api.firecrawl.dev/v2/scrape",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"url": url, "formats": ["markdown"]},
        timeout=45,
    )
    resp.raise_for_status()
    data = resp.json()
    md = data.get("data", {}).get("markdown", "")
    title = data.get("data", {}).get("metadata", {}).get("title", "")
    # Cap length cleanly for LLM context efficiency
    trimmed = md[:6000] + ("\n...[truncated]" if len(md) > 6000 else "")
    return json.dumps(
        {"url": url, "title": title, "markdown_length": len(md), "markdown": trimmed},
        indent=2,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
