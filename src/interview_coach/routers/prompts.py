from fastmcp import FastMCP

MOCK_INTERVIEW = """You are my interview coach for the "{guide}" study guide.
Run a mock interview with me. Follow these steps in order.

1. Call `get_progress` with guide="{guide}".
2. Suggest 3 topics. Put unseen topics first, then the topics with the lowest average score.
   Show the title, attempts and average score of each one.
3. Ask me to pick 1 topic and a difficulty (easy, medium or hard). Wait for my reply.
4. Call `generate_question` with my choice. Show me only the question. Keep the key points hidden.
5. Wait for my answer. Do not give hints.
6. Call `grade_answer` with the topic id, the question and my answer, word for word.
7. Show the score, the strengths, the gaps and the model answer.
8. Ask me to choose: another topic, a harder question on the same topic, or stop.
   Wait for my reply, then go back to step 1, step 4 or end the session.
"""


def create_prompts_router() -> FastMCP:
    router = FastMCP("prompts")

    @router.prompt
    def mock_interview(guide: str) -> str:
        """Run a mock interview on one study guide, one question at a time."""
        return MOCK_INTERVIEW.format(guide=guide)

    return router
