import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from interview_coach.app.models import Topic, TopicProgress

SCHEMA = """
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY,
    topic_id TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    score INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


@contextmanager
def connect(db_path: Path) -> Iterator[sqlite3.Connection]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(SCHEMA)
        yield connection
        connection.commit()
    finally:
        connection.close()


def save_attempt(db_path: Path, topic_id: str, question: str, answer: str, score: int) -> None:
    with connect(db_path) as connection:
        connection.execute(
            "INSERT INTO attempts (topic_id, question, answer, score) VALUES (?, ?, ?, ?)",
            (topic_id, question, answer, score),
        )


def get_progress(db_path: Path, topics: list[Topic]) -> list[TopicProgress]:
    """Return progress for the given topics: unseen topics first, then lowest average score."""
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT topic_id, COUNT(*), AVG(score) FROM attempts GROUP BY topic_id"
        ).fetchall()
    stats = {topic_id: (attempts, average) for topic_id, attempts, average in rows}

    progress = []
    for topic in topics:
        attempts, average = stats.get(topic.id, (0, None))
        progress.append(
            TopicProgress(
                topic_id=topic.id,
                title=topic.title,
                attempts=attempts,
                average_score=None if average is None else round(average, 1),
            )
        )
    return sorted(progress, key=lambda p: (p.attempts > 0, p.average_score or 0))
