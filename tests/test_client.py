from interview_coach.client import choose_difficulty


def test_difficulty_follows_past_scores():
    assert choose_difficulty(0, None) == "easy"
    assert choose_difficulty(3, 4.5) == "medium"
    assert choose_difficulty(2, 8.0) == "hard"
