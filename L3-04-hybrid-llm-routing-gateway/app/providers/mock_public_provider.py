from app.providers.base import ProviderResult


class MockPublicProvider:

    async def generate(self, prompt: str) -> ProviderResult:

        return ProviderResult(
            response=(
                "Mock public provider response. "
                "The local provider was unavailable, "
                "so the gateway successfully performed "
                "a fallback."
            ),
            provider="public",
        )