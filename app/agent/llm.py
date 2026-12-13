from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings


def create_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        temperature=0,
        api_key=settings.google_api_key,
        timeout=settings.llm_timeout,
        max_retries=settings.llm_max_retries,
    )
