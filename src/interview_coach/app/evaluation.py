import json
from pathlib import Path

from pydantic import BaseModel, Field


class EvalSample(BaseModel):
    topic_id: str
    question: str
    answer: str
    expected_min: int = Field(ge=0, le=10)
    expected_max: int = Field(ge=0, le=10)

    def band_error(self, score: int) -> int:
        """How many points the score falls outside the expected band. 0 means inside."""
        return max(self.expected_min - score, 0, score - self.expected_max)


class EvalReport(BaseModel):
    samples: int
    in_band_rate: float
    mean_band_error: float


def load_dataset(path: Path) -> list[EvalSample]:
    return [EvalSample(**item) for item in json.loads(path.read_text(encoding="utf-8"))]


def score_results(samples: list[EvalSample], scores: list[int]) -> EvalReport:
    """Compare the grader's scores with the expected band of each sample."""
    errors = [sample.band_error(score) for sample, score in zip(samples, scores, strict=True)]
    return EvalReport(
        samples=len(errors),
        in_band_rate=sum(error == 0 for error in errors) / len(errors),
        mean_band_error=sum(errors) / len(errors),
    )
