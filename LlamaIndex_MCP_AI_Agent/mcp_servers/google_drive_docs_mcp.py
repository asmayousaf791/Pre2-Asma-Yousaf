"""
Official MCP Server for Google Drive & Google Docs (stdio transport via FastMCP).
Exposes standardized MCP tools to any MCP Client (e.g., LlamaIndex McpToolSpec):
  - create_google_doc(title, content)
  - append_to_google_doc(document_id, text)
  - read_google_doc(document_id)
  - list_drive_files(query, max_results)
"""

import json
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from mcp.server.mcpserver import MCPServer


SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.metadata.readonly",
    "https://www.googleapis.com/auth/documents",
]

PROJECT_DIR = Path(__file__).resolve().parent.parent
TOKEN_FILE = PROJECT_DIR / "token.json"

mcp = MCPServer("google-drive-docs-mcp")


def _get_creds() -> Credentials:
    if not TOKEN_FILE.exists():
        raise RuntimeError(
            "Google Drive token.json not found! Run `python G:\\AI_Agent_Project\\auth_google.py` once to sign in."
        )
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return creds


@mcp.tool()
def create_google_doc(title: str, content: str) -> str:
    """
    Create a brand-new Google Doc in Google Drive with the given title and write
    the provided text content inside it. Returns the document_id and clickable URL.
    """
    creds = _get_creds()
    docs_service = build("docs", "v1", credentials=creds)
    doc = docs_service.documents().create(body={"title": title}).execute()
    doc_id = doc["documentId"]

    if content and content.strip():
        docs_service.documents().batchUpdate(
            documentId=doc_id,
            body={
                "requests": [
                    {
                        "insertText": {
                            "location": {"index": 1},
                            "text": content.strip() + "\n",
                        }
                    }
                ]
            },
        ).execute()

    return json.dumps(
        {
            "status": "created",
            "title": title,
            "document_id": doc_id,
            "url": f"https://docs.google.com/document/d/{doc_id}/edit",
        },
        indent=2,
    )


@mcp.tool()
def append_to_google_doc(document_id: str, text: str) -> str:
    """
    Append additional text data to the end of an existing Google Doc using its document_id.
    """
    creds = _get_creds()
    docs_service = build("docs", "v1", credentials=creds)
    doc = docs_service.documents().get(documentId=document_id).execute()
    end_index = doc["body"]["content"][-1]["endIndex"] - 1

    docs_service.documents().batchUpdate(
        documentId=document_id,
        body={
            "requests": [
                {
                    "insertText": {
                        "location": {"index": max(1, end_index)},
                        "text": "\n" + text.strip() + "\n",
                    }
                }
            ]
        },
    ).execute()

    return json.dumps(
        {
            "status": "appended",
            "document_id": document_id,
            "url": f"https://docs.google.com/document/d/{document_id}/edit",
        },
        indent=2,
    )


@mcp.tool()
def read_google_doc(document_id: str) -> str:
    """Read and return the plain text content of an existing Google Doc by its document_id."""
    creds = _get_creds()
    docs_service = build("docs", "v1", credentials=creds)
    doc = docs_service.documents().get(documentId=document_id).execute()
    parts = []
    for elem in doc.get("body", {}).get("content", []):
        para = elem.get("paragraph")
        if not para:
            continue
        for run in para.get("elements", []):
            txt = run.get("textRun", {}).get("content")
            if txt:
                parts.append(txt)
    return json.dumps(
        {"title": doc.get("title"), "document_id": document_id, "content": "".join(parts).strip()},
        indent=2,
    )


@mcp.tool()
def list_drive_files(query: str = "", max_results: int = 10) -> str:
    """List recent files (including Google Docs) in the user's Google Drive, optionally filtered by name."""
    creds = _get_creds()
    drive_service = build("drive", "v3", credentials=creds)
    q_str = "trashed = false"
    if query and query.strip():
        safe = query.strip().replace("'", "")
        q_str += f" and name contains '{safe}'"
    res = (
        drive_service.files()
        .list(
            q=q_str,
            pageSize=int(max_results),
            fields="files(id, name, mimeType, webViewLink, modifiedTime)",
            orderBy="modifiedTime desc",
        )
        .execute()
    )
    return json.dumps(res.get("files", []), indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
