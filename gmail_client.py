import os
import base64
import re
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from bs4 import BeautifulSoup

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def get_gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def extract_body(payload) -> str:
    """Recursively extract plain text from email payload."""
    body = ""
    if "parts" in payload:
        for part in payload["parts"]:
            body += extract_body(part)
    else:
        mime = payload.get("mimeType", "")
        data = payload.get("body", {}).get("data", "")
        if data:
            decoded = base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore")
            if mime == "text/plain":
                body += decoded
            elif mime == "text/html":
                body += BeautifulSoup(decoded, "html.parser").get_text(separator=" ")
    return body.strip()


def parse_message(msg: dict) -> dict:
    headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
    return {
        "id": msg["id"],
        "thread_id": msg["threadId"],
        "subject": headers.get("Subject", "(no subject)"),
        "from": headers.get("From", ""),
        "to": headers.get("To", ""),
        "date": headers.get("Date", ""),
        "snippet": msg.get("snippet", ""),
        "body": extract_body(msg["payload"])[:4000],  # cap at 4k chars for LLM
    }


def fetch_emails_by_date(service, date_str: str, max_results: int = 15) -> list[dict]:
    """date_str: YYYY/MM/DD"""
    query = f"after:{date_str} before:{date_str}"
    # Gmail date query is inclusive for the day
    results = service.users().messages().list(
        userId="me", q=f"after:{date_str}", maxResults=max_results
    ).execute()
    messages = results.get("messages", [])
    emails = []
    for m in messages:
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        emails.append(parse_message(msg))
    return emails


def fetch_emails_by_sender(service, sender: str, max_results: int = 10) -> list[dict]:
    results = service.users().messages().list(
        userId="me", q=f"from:{sender}", maxResults=max_results
    ).execute()
    messages = results.get("messages", [])
    emails = []
    for m in messages:
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        emails.append(parse_message(msg))
    return emails


def search_emails(service, query: str, max_results: int = 10) -> list[dict]:
    results = service.users().messages().list(
        userId="me", q=query, maxResults=max_results
    ).execute()
    messages = results.get("messages", [])
    emails = []
    for m in messages:
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        emails.append(parse_message(msg))
    return emails