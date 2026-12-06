"""Single-tool MCP server for local development and private Cloud Run."""
import json
import logging
import math
import os
from typing import Annotated, Any

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("weather")
API_URL = "https://api.open-meteo.com/v1/forecast"
MAX_RESPONSE_BYTES = 65536
allowed_hosts = [h.strip() for h in os.getenv(
    "MCP_ALLOWED_HOSTS", "127.0.0.1:*,localhost:*"
).split(",") if h.strip()]
if os.getenv("K_SERVICE") and not os.getenv("MCP_ALLOWED_HOSTS"):
    raise RuntimeError("Set MCP_ALLOWED_HOSTS to the Cloud Run service hostname")
mcp = FastMCP(
    "weather-poc", host=os.getenv("HOST", "127.0.0.1"),
    port=int(os.getenv("PORT", "8000")), stateless_http=True, json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True, allowed_hosts=allowed_hosts,
        allowed_origins=[],
    ),
)


async def fetch_weather(latitude: float, longitude: float) -> dict:
    if not (math.isfinite(latitude) and -90 <= latitude <= 90
            and math.isfinite(longitude) and -180 <= longitude <= 180):
        raise ValueError("Coordinates must be finite: latitude -90..90, longitude -180..180")
    params = {
        "latitude": latitude, "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
        "timezone": "UTC",
    }
    log.info("REST request: GET %s latitude=%s longitude=%s", API_URL, latitude, longitude)
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            async with client.stream("GET", API_URL, params=params) as response:
                response.raise_for_status()
                body = bytearray()
                async for chunk in response.aiter_bytes():
                    body.extend(chunk)
                    if len(body) > MAX_RESPONSE_BYTES:
                        raise ValueError("Weather provider response exceeded size limit")
                data = json.loads(body)
        result = {
            "source": "Open-Meteo", "source_url": "https://open-meteo.com/",
            "latitude": data["latitude"], "longitude": data["longitude"],
            "timezone": data["timezone"], "current": data["current"],
            "units": data["current_units"],
        }
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        log.warning("Weather provider failed: %s", type(exc).__name__)
        raise ValueError("Weather provider unavailable or returned an invalid response; retry later") from exc
    log.info("REST response received; returning structured weather result")
    return result


@mcp.tool(structured_output=True, annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                     idempotentHint=True, openWorldHint=True))
async def get_weather(
    latitude: Annotated[float, Field(ge=-90, le=90, description="Latitude in degrees")],
    longitude: Annotated[float, Field(ge=-180, le=180, description="Longitude in degrees")],
) -> dict[str, Any]:
    """Get current model-based weather for coordinates from Open-Meteo, in UTC."""
    log.info("MCP tools/call: get_weather")
    return await fetch_weather(latitude, longitude)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
