"""
converter_server.py — MCP server with three unit-conversion tools.
Run directly only for testing; normally spawned by the client.
"""
import sys
import logging
from mcp.server.fastmcp import FastMCP

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | SERVER | %(levelname)s | %(message)s",
    stream=sys.stderr,   # stdout must stay clean for MCP protocol
)
log = logging.getLogger("converter-server")

mcp = FastMCP("Converter")


@mcp.tool()
def celsius_to_fahrenheit(celsius: float) -> str:
    """Convert a temperature from Celsius to Fahrenheit."""
    result = (celsius * 9 / 5) + 32
    log.info(f"{celsius}°C → {result}°F")
    return f"{celsius}°C = {result:.2f}°F"


@mcp.tool()
def km_to_miles(km: float) -> str:
    """Convert kilometres to miles."""
    result = km * 0.621371
    log.info(f"{km} km → {result} miles")
    return f"{km} km = {result:.4f} miles"


@mcp.tool()
def kg_to_pounds(kg: float) -> str:
    """Convert kilograms to pounds."""
    result = kg * 2.20462
    log.info(f"{kg} kg → {result} lbs")
    return f"{kg} kg = {result:.4f} lbs"


if __name__ == "__main__":
    log.info("Starting converter MCP server...")
    mcp.run(transport="stdio")
