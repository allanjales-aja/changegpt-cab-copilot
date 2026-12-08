from services.providers.gemini_provider import (
    GeminiProvider
)
from config.settings import (
    MODEL_PROVIDER
)


def get_provider(
    MODEL_PROVIDER
):

    if MODEL_PROVIDER == "gemini":

        return GeminiProvider()

    if MODEL_PROVIDER == "openai":

        return OpenAIProvider()

    if MODEL_PROVIDER == "claude":

        return ClaudeProvider()

    raise ValueError(
        "Unsupported provider"
    )