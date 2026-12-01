import sys

from interview_coach.app.coach import Coach
from interview_coach.app.evaluation import load_dataset, score_results
from interview_coach.app.gemini import create_client
from interview_coach.app.guides import load_topics
from interview_coach.config.settings import settings

PASS_RATE = 0.8


def main() -> None:
    """Grade every sample in the dataset and check the scores land in the expected band."""
    samples = load_dataset(settings.eval_dataset_path)
    topics = load_topics(settings.guides_dir)
    coach = Coach(create_client(settings), settings.gemini_model)

    scores = []
    for sample in samples:
        grade = coach.grade_answer(topics[sample.topic_id], sample.question, sample.answer)
        scores.append(grade.score)
        result = "PASS" if sample.band_error(grade.score) == 0 else "FAIL"
        band = f"{sample.expected_min}-{sample.expected_max}"
        print(f"{result}  score {grade.score:>2}  expected {band:>5}  {sample.topic_id}")

    report = score_results(samples, scores)
    print(f"\nIn band: {report.in_band_rate:.0%} of {report.samples} samples")
    print(f"Mean band error: {report.mean_band_error:.2f} points")
    sys.exit(0 if report.in_band_rate >= PASS_RATE else 1)
