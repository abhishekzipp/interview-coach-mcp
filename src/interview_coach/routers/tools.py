from pathlib import Path

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from interview_coach.app import database
from interview_coach.app.coach import Coach
from interview_coach.app.models import Difficulty, Grade, Question, Topic, TopicProgress


def create_tools_router(topics: dict[str, Topic], coach: Coach, db_path: Path) -> FastMCP:
    router = FastMCP("tools")

    def find_topic(topic_id: str) -> Topic:
        if topic_id not in topics:
            raise ToolError(f"Unknown topic '{topic_id}'. Read interview://topics for valid ids.")
        return topics[topic_id]

    @router.tool
    def get_progress(guide: str) -> list[TopicProgress]:
        """Show the score history for every topic in a guide, unseen and weakest topics first."""
        guide_topics = [topic for topic in topics.values() if topic.guide == guide]
        if not guide_topics:
            guides = sorted({topic.guide for topic in topics.values()})
            raise ToolError(f"Unknown guide '{guide}'. Choose one of: {', '.join(guides)}.")
        return database.get_progress(db_path, guide_topics)

    @router.tool
    def generate_question(topic_id: str, difficulty: Difficulty = "medium") -> Question:
        """Write one interview question about a topic, based on its study notes."""
        return coach.write_question(find_topic(topic_id), difficulty)

    @router.tool
    def grade_answer(topic_id: str, question: str, answer: str) -> Grade:
        """Grade the user's answer against the topic's study notes and save the score."""
        grade = coach.grade_answer(find_topic(topic_id), question, answer)
        database.save_attempt(db_path, topic_id, question, answer, grade.score)
        return grade

    return router
