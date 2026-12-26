# src/core/chain.py
from langchain_openai import ChatOpenAI

from src.config import Settings
from src.core.prompts import get_cv_prompt
from src.schemas import CVAssessment


def build_cv_chain(settings: Settings):
    """Ghép Prompt + OpenAI Model + Structured Output theo chuẩn LCEL."""
    prompt = get_cv_prompt()
    llm = ChatOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_url_base,
        model=settings.openai_model,
        temperature=0,
    )
    # Ép kết quả trả về đúng class CVAssessment
    return prompt | llm.with_structured_output(CVAssessment)