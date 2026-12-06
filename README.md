# Weather MCP server

This server exposes one MCP tool, `get_weather(latitude, longitude)`, which returns current weather from Open-Meteo. It listens on Streamable HTTP at `http://127.0.0.1:8000/mcp` by default.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python weather_server.py
```

Set `HOST` and `PORT` to change the bind address and port. When hosting behind a different hostname, set `MCP_ALLOWED_HOSTS` to a comma-separated list of allowed host patterns. For Cloud Run, this setting is required.

Weather data: [Open-Meteo](https://open-meteo.com/).

## Weather agent

The `agent/` folder contains a Google ADK agent that uses the MCP tool. It uses
`gemini-3.5-flash` through the Gemini Developer API, which has a free tier.
Get an API key from [Google AI Studio](https://aistudio.google.com/app/apikey),
then install the agent dependency and start the server and agent in separate
terminals:

```bash
.venv/bin/pip install -r agent/requirements.txt
export GOOGLE_API_KEY="your-api-key"
export GOOGLE_GENAI_USE_VERTEXAI=false
.venv/bin/adk run agent
```

Run the weather server in the other terminal with `.venv/bin/python weather_server.py`.
Ask, for example, "What is the weather at latitude 12.9716, longitude 77.5946?"
Set `MCP_URL` to use a different MCP endpoint or `GEMINI_MODEL` to choose another
model available to your API key. Free-tier availability and limits depend on
your Google AI Studio project.
