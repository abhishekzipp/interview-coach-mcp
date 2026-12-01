from pathlib import Path

from interview_coach.app.evaluation import EvalSample, load_dataset, score_results
from interview_coach.app.guides import load_topics

DATA_DIR = Path(__file__).parents[1] / "data"


def make_sample(expected_min: int, expected_max: int) -> EvalSample:
    return EvalSample(
        topic_id="dsa/graphs",
        question="q",
        answer="a",
        expected_min=expected_min,
        expected_max=expected_max,
    )


def test_score_results_counts_scores_inside_the_band_and_measures_misses():
    samples = [make_sample(7, 10), make_sample(0, 3), make_sample(3, 7)]

    report = score_results(samples, [8, 5, 7])

    assert report.samples == 3
    assert report.in_band_rate == 2 / 3
    assert report.mean_band_error == 2 / 3


def test_dataset_samples_point_to_real_topics():
    samples = load_dataset(DATA_DIR / "evals" / "grading_dataset.json")
    topics = load_topics(DATA_DIR / "guides")

    assert len(samples) >= 20
    assert all(sample.topic_id in topics for sample in samples)
