from pathlib import Path

from interview_coach.app.guides import load_topics, parse_guide

GUIDES_DIR = Path(__file__).parents[1] / "data" / "guides"


def test_parse_guide_splits_on_level_two_headings():
    text = (
        "intro text\n"
        "## Binary Search\nbody one\n### Lower Bound\nmore\n"
        "## Tries & Hashing\nbody two\n"
    )

    topics = parse_guide("dsa", text)

    assert [t.id for t in topics] == ["dsa/binary-search", "dsa/tries-hashing"]
    assert topics[0].title == "Binary Search"
    assert topics[0].content == "body one\n### Lower Bound\nmore"


def test_every_bundled_guide_has_topics():
    topics = load_topics(GUIDES_DIR)

    guides = {t.guide for t in topics.values()}
    assert guides == {path.stem for path in GUIDES_DIR.glob("*.md")}
    assert all(t.content for t in topics.values())
