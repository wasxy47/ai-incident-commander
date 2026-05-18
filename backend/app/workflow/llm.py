"""
LLM Configuration
─────────────────
Initializes the LLM instance used across the workflow nodes.
Uses the settings injected from the environment (Groq by default).
"""

from langchain_groq import ChatGroq

from app.config import get_settings


def get_llm():
    """
    Returns a configured ChatGroq instance.
    Uses the API key and model specified in the environment.
    """
    settings = get_settings()
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature,
        max_tokens=settings.groq_max_tokens,
    )
