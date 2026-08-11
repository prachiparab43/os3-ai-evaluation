from abc import ABC, abstractmethod
from dataclasses import dataclass


class ProviderUnavailable(Exception):
    """Raised when an LLM provider is unavailable."""
    pass


@dataclass
class ProviderResult:
    """Standard result returned by an LLM provider."""

    response: str
    provider: str


# Backward-compatible name used by public_provider.py
ProviderResponse = ProviderResult


class LLMProvider(ABC):

    @abstractmethod
    async def generate(
        self,
        prompt: str,
    ) -> ProviderResult:
        pass