from google import genai
from google.genai import types
from pydantic import BaseModel

from interview_coach.app.models import Difficulty, Grade, Question, Topic

QUESTION_PROMPT = """You are a technical interviewer.
Write one {difficulty} interview question about the topic below.
Base the question only on the study notes.

Topic: {title}

Study notes:
{content}
"""

GRADE_PROMPT = """You are a strict but fair technical interviewer.
Grade the candidate's answer from 0 to 10. Use the study notes as the reference.

Topic: {title}

Question: {question}

Candidate answer:
{answer}

Study notes:
{content}
"""


class Coach:
    """Writes interview questions and grades answers with Gemini."""

    def __init__(self, client: genai.Client, model: str):
        self._client = client
        self._model = model

    def write_question(self, topic: Topic, difficulty: Difficulty) -> Question:
        prompt = QUESTION_PROMPT.format(
            difficulty=difficulty, title=topic.title, content=topic.content
        )
        return self._generate(prompt, Question)

    def grade_answer(self, topic: Topic, question: str, answer: str) -> Grade:
        prompt = GRADE_PROMPT.format(
            title=topic.title, question=question, answer=answer, content=topic.content
        )
        return self._generate(prompt, Grade)

    def _generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
            ),
        )
        return schema.model_validate_json(response.text)
