from backend.core.config import settings
from backend.ai.base import BaseAIProvider
from backend.ai.ollama import OllamaAIProvider
from backend.ai.mock import MockAIProvider

def get_ai_provider() -> BaseAIProvider:
    provider_name = settings.ai_provider.lower()
    if provider_name == "ollama":
        return OllamaAIProvider()
    else:
        return MockAIProvider()

ai_provider = get_ai_provider()
