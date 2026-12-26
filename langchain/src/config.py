import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_url_base: str = "https://aiportalapi.stu-platform.live/jpe"
    openai_model: str = "gpt-4o-mini"
    audit_log_path: str = "logs/audit.jsonl"


def load_settings() -> Settings:
    load_dotenv()

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is not set in the environment variables.")

    # Dùng `or` để biến có mặt nhưng để trống vẫn nhận giá trị mặc định
    return Settings(
        openai_api_key=openai_api_key,
        openai_url_base=os.getenv("OPENAI_API_BASE") or Settings.openai_url_base,
        openai_model=os.getenv("OPENAI_MODEL") or Settings.openai_model,
        audit_log_path=os.getenv("AUDIT_LOG_PATH") or Settings.audit_log_path,
    )
