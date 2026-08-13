"""
postgres_mcp_client.py — connects to Postgres via MCP using mcp.json config.

mcp.json should look like:
{
    "mcpServers": {
        "postgres": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-postgres", "postgresql://user:password@localhost:5432/mydb"]
        }
    }
}
"""

import asyncio
import json
import logging
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("pg-mcp")


def load_server_params(config_path: str = "mcp.json") -> StdioServerParameters:
    """Read mcp.json and return StdioServerParameters for the postgres server."""
    with open(config_path, "r") as f:
        config = json.load(f)

    pg = config["mcpServers"]["postgres"]
    return StdioServerParameters(
        command=pg["command"],
        args=pg["args"],
    )


async def run_query(session: ClientSession, sql: str) -> str:
    """Execute a SQL query and return the result as a string."""
    result = await session.call_tool("query", {"sql": sql})
    return result.content[0].text if result.content else "(no result)"


async def main():
    log.info("Loading mcp.json...")
    server = load_server_params("mcp.json")

    log.info("Starting Postgres MCP server...")
    async with stdio_client(server) as (read, write):
        log.info("Connected.")

        async with ClientSession(read, write) as session:
            await session.initialize()
            log.info("Session ready.")

            # Show available tools and their schemas
            tools = await session.list_tools()
            log.info(f"Tools: {[t.name for t in tools.tools]}")

            print("\n── Tool Schemas ─────────────────────────────────────────")
            for tool in tools.tools:
                print(f"  {tool.name}: {tool.inputSchema}")

            # ── Smoke test ────────────────────────────────────────────────────
            print("\n── Smoke Test ───────────────────────────────────────────")
            print(await run_query(session, "SELECT 1 AS alive;"))

            # ── List tables ───────────────────────────────────────────────────
            print("\n── Tables ───────────────────────────────────────────────")
            print(await run_query(session, """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """))

            # ── Add your queries below ────────────────────────────────────────
            # print(await run_query(session, "SELECT * FROM your_table LIMIT 5;"))

            print("─────────────────────────────────────────────────────────\n")


if __name__ == "__main__":
    asyncio.run(main())
