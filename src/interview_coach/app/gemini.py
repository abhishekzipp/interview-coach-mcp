import os

from google import genai
from opik.integrations.genai import track_genai

from interview_coach.config.settings import Settings


def create_client(settings: Settings) -> genai.Client:
    """Create a Gemini client. Every call is traced in Opik when an Opik key is set."""
    client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
    if settings.opik_api_key is None:
        return client

    os.environ["OPIK_API_KEY"] = settings.opik_api_key.get_secret_value()
    if settings.opik_workspace:
        os.environ["OPIK_WORKSPACE"] = settings.opik_workspace
    return track_genai(client, project_name=settings.opik_project_name)
