from services.providers.gemini_provider import (
    GeminiProvider
)
from services.providers.puter_provider import (
    PuterProvider
)
from config.settings import (
    MODEL_PROVIDER
)


def get_provider(provider_name=None):

    selected_provider = (
        provider_name
        if provider_name is not None
        else MODEL_PROVIDER
    )

    if selected_provider == "gemini":

        return GeminiProvider()

    if selected_provider == "puter":

        raise RuntimeError(
            "Puter.js is browser-side. Use the Streamlit Puter.js component "
            "for assessments; this provider is not available in server-side benchmarks."
        )

    raise ValueError(
        "Unsupported provider"
    )