"""
One-Time Google Drive & Docs OAuth Sign-In Helper (G:\AI_Agent_Project\auth_google.py)
Opens browser once so you click 'Allow', then saves token.json for automatic MCP Server use.
"""

from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.metadata.readonly",
    "https://www.googleapis.com/auth/documents",
]

BASE_DIR = Path(__file__).resolve().parent
CREDS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def authorize() -> Credentials:
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDS_FILE.exists():
                raise FileNotFoundError(f"Missing {CREDS_FILE}")
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            creds = flow.run_local_server(
                port=8765,
                open_browser=True,
                authorization_prompt_message="GOOGLE_AUTH_URL: {url}",
                success_message="Success! Google Drive & Docs MCP is now authorized. You can close this tab.",
            )
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    print(f"[SUCCESS] Google Drive & Docs OAuth token saved to: {TOKEN_FILE}")
    return creds


if __name__ == "__main__":
    authorize()
