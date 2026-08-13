"""
converter_client.py — spawns converter_server.py and calls its tools.

Usage:
    python converter_client.py

Both files must be in the same directory.
"""
import sys
import asyncio
import logging
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | CLIENT | %(levelname)s | %(message)s",
)
log = logging.getLogger("converter-client")

# Server script sits next to this file
SERVER_PATH = str(Path(__file__).parent / "03_Lab_MCP_Server_Simple.py")


async def call(session: ClientSession, tool: str, args: dict) -> str:
    """Helper: call a tool and return the text content."""
    res = await session.call_tool(tool, args)
    return res.content[0].text if res.content else "(no response)"


async def main():
    log.info(f"Python  : {sys.executable}")
    log.info(f"Server  : {SERVER_PATH}")

    server_params = StdioServerParameters(
        command=sys.executable,   # same venv as the client
        args=[SERVER_PATH],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            log.info(f"Tools   : {[t.name for t in tools.tools]}")

            print("\n── Conversions ──────────────────────────")

            result = await call(session, "celsius_to_fahrenheit", {"celsius": 100})
            print(f"  {result}")

            result = await call(session, "km_to_miles", {"km": 42.195})   # marathon distance
            print(f"  {result}")

            result = await call(session, "kg_to_pounds", {"kg": 70})
            print(f"  {result}")

            print("─────────────────────────────────────────\n")


if __name__ == "__main__":
    asyncio.run(main())
