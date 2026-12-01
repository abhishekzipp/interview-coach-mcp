from typing import Literal

from pydantic import BaseModel, Field

Difficulty = Literal["easy", "medium", "hard"]


class Topic(BaseModel):
    id: str
    guide: str
    title: str
    content: str


class Question(BaseModel):
    question: str = Field(description="One interview question, as the interviewer would ask it.")
    key_points: list[str] = Field(description="Points a strong answer must cover.")


class Grade(BaseModel):
    score: int = Field(ge=0, le=10, description="0 is wrong or empty, 10 is interview-ready.")
    strengths: list[str] = Field(description="What the answer got right.")
    gaps: list[str] = Field(description="What the answer missed or got wrong.")
    model_answer: str = Field(description="A short answer that would score 10.")


class TopicProgress(BaseModel):
    topic_id: str
    title: str
    attempts: int
    average_score: float | None
