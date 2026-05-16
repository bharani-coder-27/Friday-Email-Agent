import json
from datetime import datetime
from fastmcp import FastMCP
from gmail_client import (
    get_gmail_service,
    fetch_emails_by_date,
    fetch_emails_by_sender,
    search_emails,
    parse_message
)

mcp = FastMCP("gmail-agent")

_service = None

def get_service():
    global _service
    if _service is None:
        _service = get_gmail_service()
    return _service


@mcp.tool()
def get_today_emails(max_results: int = 20) -> str:
    """Fetch all emails received today."""
    today = datetime.now().strftime("%Y/%m/%d")
    try:
        emails = fetch_emails_by_date(get_service(), today, max_results)
        if not emails:
            return "No emails found for today."
        return json.dumps(emails, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_emails_by_date(date: str, max_results: int = 15) -> str:
    """
    Fetch emails by a specific date.
    date format: YYYY/MM/DD e.g. 2025/05/10
    """
    try:
        emails = fetch_emails_by_date(get_service(), date, max_results)
        if not emails:
            return f"No emails found for {date}."
        return json.dumps(emails, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_emails_from_sender(sender_name_or_email: str, max_results: int = 10) -> str:
    """
    Fetch emails from a specific person by name or email address.
    sender_name_or_email: name like 'Priya' or full email like 'priya@gmail.com'
    """
    try:
        emails = fetch_emails_by_sender(get_service(), sender_name_or_email, max_results)
        if not emails:
            return f"No emails found from '{sender_name_or_email}'."
        return json.dumps(emails, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def search_inbox(query: str, max_results: int = 10) -> str:
    """
    Search emails using a keyword or Gmail search syntax.
    Examples: 'invoice', 'subject:meeting', 'has:attachment', 'is:unread'
    """
    try:
        emails = search_emails(get_service(), query, max_results)
        if not emails:
            return f"No emails matching '{query}'."
        return json.dumps(emails, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_date_range_emails(start_date: str, end_date: str, max_results: int = 20) -> str:
    """
    Fetch emails between two dates.
    Both dates in format YYYY/MM/DD
    Example: start_date='2025/05/01', end_date='2025/05/10'
    """
    try:
        service = get_service()
        results = service.users().messages().list(
            userId="me",
            q=f"after:{start_date} before:{end_date}",
            maxResults=max_results
        ).execute()
        messages = results.get("messages", [])
        emails = []
        for m in messages:
            msg = service.users().messages().get(
                userId="me", id=m["id"], format="full"
            ).execute()
            emails.append(parse_message(msg))
        if not emails:
            return f"No emails found between {start_date} and {end_date}."
        return json.dumps(emails, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    print("Starting FastMCP Gmail server on http://localhost:8000 ...")
    mcp.run(transport="sse", host="127.0.0.1", port=8000)