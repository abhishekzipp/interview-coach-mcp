import argparse
import asyncio
import os
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from fastmcp.exceptions import ToolError

from interview_coach.app.models import Difficulty

SUGGESTED_TOPICS = 3


def choose_difficulty(attempts: int, average_score: float | None) -> Difficulty:
    """Start new topics easy, push strong topics hard."""
    if attempts == 0 or average_score is None:
        return "easy"
    if average_score >= 7:
        return "hard"
    return "medium"


def ask_number(prompt: str, highest: int) -> int:
    while True:
        reply = input(prompt).strip()
        if reply.isdigit() and 1 <= int(reply) <= highest:
            return int(reply)
        print(f"Enter a number from 1 to {highest}.")


def print_grade(grade: dict) -> None:
    print(f"\nScore: {grade['score']}/10")
    print("Strengths:")
    for point in grade["strengths"]:
        print(f"  + {point}")
    print("Gaps:")
    for point in grade["gaps"]:
        print(f"  - {point}")
    print(f"Model answer:\n  {grade['model_answer']}")


async def run_interview(guide: str) -> None:
    transport = StdioTransport(command="interview-coach", args=[], log_file=Path(os.devnull))
    async with Client(transport) as client:
        while True:
            progress = await client.call_tool("get_progress", {"guide": guide})
            topics = progress.structured_content["result"][:SUGGESTED_TOPICS]

            print("\nSuggested topics:")
            for number, topic in enumerate(topics, start=1):
                seen = "new" if topic["attempts"] == 0 else f"avg {topic['average_score']}"
                print(f"  {number}. {topic['title']} ({seen})")
            topic = topics[ask_number("Pick a topic: ", len(topics)) - 1]

            difficulty = choose_difficulty(topic["attempts"], topic["average_score"])
            question = await client.call_tool(
                "generate_question", {"topic_id": topic["topic_id"], "difficulty": difficulty}
            )
            question_text = question.structured_content["question"]
            print(f"\n[{difficulty}] {question_text}")

            answer = input("\nYour answer: ")
            grade = await client.call_tool(
                "grade_answer",
                {"topic_id": topic["topic_id"], "question": question_text, "answer": answer},
            )
            print_grade(grade.structured_content)

            if input("\nAnother question? [y/N] ").strip().lower() != "y":
                return


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a mock interview in the terminal.")
    parser.add_argument("guide", help="Guide name, for example dsa or lld")
    args = parser.parse_args()
    try:
        asyncio.run(run_interview(args.guide))
    except ToolError as error:
        raise SystemExit(f"Error: {error}") from None
    except KeyboardInterrupt, EOFError:
        print()
