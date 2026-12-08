from services.providers.gemini_provider import (
    GeminiProvider
)
from services.providers.puter_provider import (
    PuterProvider
)
from config.settings import (
    MODEL_PROVIDER
)


def get_provider():

    if MODEL_PROVIDER == "gemini":

        return GeminiProvider()

    if MODEL_PROVIDER == "puter":

        raise RuntimeError(
            "Puter.js is browser-side. Use the Streamlit Puter.js component "
            "for assessments; this provider is not available in server-side benchmarks."
        )

    raise ValueError(
        "Unsupported provider"
    )