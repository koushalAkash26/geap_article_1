
"""A small, tool-free ADK agent for the article's first example.

Run from the repository root with: .venv/bin/python agent/agent2.py
"""

import asyncio
import os

from google.adk.agents import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai import types


root_agent = LlmAgent(
    name="simple_agent",
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
    description="A friendly assistant with no external tools.",
    instruction=(
        "Be friendly and concise. You have no tools or access to live data. "
        "If asked for current weather or other changing facts, explain that "
        "you cannot verify them in real time. Do not invent a live reading."
    ),
    tools=[],
)


async def main() -> None:
    runner = InMemoryRunner(agent=root_agent, app_name="simple_agent_demo")
    session = await runner.session_service.create_session(
        app_name="simple_agent_demo", user_id="local_user"
    )
    print("Tool-free ADK agent. Type 'exit' to quit.")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        message = types.Content(role="user", parts=[types.Part(text=question)])
        async for event in runner.run_async(
            user_id="local_user", session_id=session.id, new_message=message
        ):
            if event.is_final_response() and event.content:
                answer = "".join(
                    part.text or "" for part in event.content.parts if part.text
                )
                print(f"Agent: {answer}")


if __name__ == "__main__":
    asyncio.run(main())
