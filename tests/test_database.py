from interview_coach.app.database import get_progress, save_attempt
from interview_coach.app.models import Topic


def make_topic(slug: str) -> Topic:
    return Topic(id=f"dsa/{slug}", guide="dsa", title=slug, content="notes")


def test_progress_lists_unseen_topics_first_then_lowest_scores(tmp_path):
    db_path = tmp_path / "coach.db"
    graphs, trees, heaps = make_topic("graphs"), make_topic("trees"), make_topic("heaps")
    save_attempt(db_path, graphs.id, "q1", "a1", 8)
    save_attempt(db_path, trees.id, "q2", "a2", 3)
    save_attempt(db_path, trees.id, "q3", "a3", 6)

    progress = get_progress(db_path, [graphs, trees, heaps])

    assert [(p.topic_id, p.attempts, p.average_score) for p in progress] == [
        ("dsa/heaps", 0, None),
        ("dsa/trees", 2, 4.5),
        ("dsa/graphs", 1, 8.0),
    ]
