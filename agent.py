import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

load_dotenv()

SYSTEM_PROMPT = """You are a local Gmail assistant. Your job is to help the user read, search, and understand their emails.

When summarizing emails:
- Extract: sender, subject, date, key points, any action items
- Be concise and clear
- Group related emails when there are multiple
- Flag anything urgent or requiring a reply

When the user says "today", use get_today_emails.
When they mention a person's name, use get_emails_from_sender.
When they mention a date or date range, use get_emails_by_date or get_date_range_emails.
When they search for a topic or keyword, use search_inbox.

Always format output cleanly. No JSON in your final answer — translate everything to readable text."""


async def create_agent():
    llm = ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "llama3.1"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0,
    )

    client = MultiServerMCPClient({
        "gmail": {
            "url": "http://127.0.0.1:8000/sse",
            "transport": "sse",
        }
    })

    tools = await client.get_tools()

    print(f"  Loaded {len(tools)} tools from FastMCP server:")
    for t in tools:
        print(f"    - {t.name}")

    agent = create_react_agent(
        llm,
        tools,
        prompt=SystemMessage(content=SYSTEM_PROMPT)
    )

    return agent