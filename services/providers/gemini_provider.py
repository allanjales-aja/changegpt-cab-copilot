from services.providers.provider_interface import (
    ProviderInterface
)

from services.gemini_service import (
    generate_content
)


class GeminiProvider(
    ProviderInterface
):

    def generate(
        self,
        prompt,
        model_name=None
    ):

        return generate_content(
            prompt,
            model_name
        )