from fastmcp import FastMCP

from interview_coach.app.coach import Coach
from interview_coach.app.gemini import create_client
from interview_coach.app.guides import load_topics
from interview_coach.config.settings import settings
from interview_coach.routers.prompts import create_prompts_router
from interview_coach.routers.resources import create_resources_router
from interview_coach.routers.tools import create_tools_router


def create_server() -> FastMCP:
    topics = load_topics(settings.guides_dir)
    coach = Coach(create_client(settings), settings.gemini_model)

    mcp = FastMCP(settings.server_name, version=settings.server_version)
    mcp.mount(create_tools_router(topics, coach, settings.database_path))
    mcp.mount(create_resources_router(topics))
    mcp.mount(create_prompts_router())
    return mcp


mcp = create_server()


def main() -> None:
    mcp.run()
