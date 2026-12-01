from fastmcp import FastMCP
from fastmcp.exceptions import ResourceError

from interview_coach.app.models import Topic


def create_resources_router(topics: dict[str, Topic]) -> FastMCP:
    router = FastMCP("resources")

    @router.resource("interview://topics", mime_type="text/markdown")
    def list_topics() -> str:
        """Every topic id and title, across all study guides."""
        return "\n".join(f"- `{topic.id}`: {topic.title}" for topic in topics.values())

    @router.resource("interview://topics/{guide}/{slug}", mime_type="text/markdown")
    def read_topic(guide: str, slug: str) -> str:
        """The study notes for one topic."""
        topic = topics.get(f"{guide}/{slug}")
        if topic is None:
            raise ResourceError(f"Unknown topic '{guide}/{slug}'.")
        return f"# {topic.title}\n\n{topic.content}"

    return router
