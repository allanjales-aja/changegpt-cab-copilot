from services.providers.provider_interface import (
    ProviderInterface
)


class PuterProvider(
    ProviderInterface
):

    def generate(
        self,
        prompt
    ):
        raise RuntimeError(
            "Puter.js must be executed in the user's browser."
        )
