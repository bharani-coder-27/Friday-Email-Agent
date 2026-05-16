import asyncio
import sys
from agent import create_agent

BANNER = """
=====================================
  FRIDAY -- Gmail Agent
  local | private | powered by llama3
  tools served via FastMCP (SSE)
=====================================
Commands: type your query naturally
Type 'exit' or 'quit' to stop
-------------------------------------
"""

def print_separator():
    print("-" * 45)


async def run():
    print(BANNER)
    print("Connecting to FastMCP server at http://localhost:8000 ...")
    print("(make sure mcp_server.py is running in another terminal)\n")

    try:
        agent = await create_agent()
    except Exception as e:
        print(f"[ERROR] Could not connect to FastMCP server: {e}")
        print("\nMake sure you ran: python mcp_server.py")
        sys.exit(1)

    print("\nReady. Ask me about your emails.\n")

    while True:
        try:
            query = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break

        if not query:
            continue
        if query.lower() in ("exit", "quit", "q"):
            print("Goodbye.")
            break

        print_separator()

        try:
            result = await agent.ainvoke({"messages": [("human", query)]})
            final = result["messages"][-1].content
            print(f"\nAgent: {final}\n")
        except Exception as e:
            print(f"\n[ERROR] {e}\n")

        print_separator()


if __name__ == "__main__":
    asyncio.run(run())