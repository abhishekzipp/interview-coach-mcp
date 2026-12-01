import re
from pathlib import Path

from interview_coach.app.models import Topic


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def parse_guide(guide: str, text: str) -> list[Topic]:
    """Split a markdown guide into topics, one per `## ` heading."""
    topics = []
    for section in re.split(r"(?m)^## ", text)[1:]:
        title, _, content = section.partition("\n")
        topics.append(
            Topic(
                id=f"{guide}/{slugify(title)}",
                guide=guide,
                title=title.strip(),
                content=content.strip(),
            )
        )
    return topics


def load_topics(guides_dir: Path) -> dict[str, Topic]:
    """Load every `*.md` guide in a folder. The file name is the guide name."""
    topics = {}
    for path in sorted(guides_dir.glob("*.md")):
        for topic in parse_guide(path.stem, path.read_text(encoding="utf-8")):
            topics[topic.id] = topic
    return topics
