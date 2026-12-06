"""ADK agent that uses the local weather MCP server."""

import os

from google.adk.agents import LlmAgent
from google.adk.tools import McpToolset
from google.adk.tools.mcp_tool import StreamableHTTPConnectionParams


root_agent = LlmAgent(
    name="weather_agent",
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
    description="Answers current weather questions using the weather MCP server.",
    instruction=(
        "Answer questions about current weather. When the user supplies latitude "
        "and longitude, call get_weather. If they give only a place name, ask "
        "for coordinates instead of guessing. Include the provider timestamp "
        "and units in the answer. Describe the result as model-based weather."
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp"),
                timeout=30.0,
            ),
            tool_filter=["get_weather"],
        )
    ],
)
