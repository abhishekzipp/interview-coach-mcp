from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore")

    server_name: str = "interview-coach"
    server_version: str = "0.1.0"
    gemini_api_key: SecretStr
    gemini_model: str = "gemini-3.8-flash"
    opik_api_key: SecretStr | None = None
    opik_workspace: str | None = None
    opik_project_name: str = "interview-coach"
    guides_dir: Path = PROJECT_ROOT / "data" / "guides"
    database_path: Path = PROJECT_ROOT / "db" / "coach.db"
    eval_dataset_path: Path = PROJECT_ROOT / "data" / "evals" / "grading_dataset.json"


settings = Settings()
