from abc import (
    ABC,
    abstractmethod
)


class ProviderInterface(
    ABC
):

    @abstractmethod
    def generate(
        self,
        prompt
    ):
        pass