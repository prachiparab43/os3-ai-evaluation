import time
from openai import AsyncOpenAI
from openai import (
    APIError,
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
)

from app.config import OPENAI_API_KEY, PUBLIC_MODEL_NAME
from app.providers.base import (
    LLMProvider,
    ProviderResponse,
    ProviderUnavailable,
)


class PublicProvider(LLMProvider):

    def __init__(self):
        self.client = None

        if OPENAI_API_KEY:
            self.client = AsyncOpenAI(
                api_key=OPENAI_API_KEY
            )

    async def generate(self, prompt: str) -> ProviderResponse:

        if self.client is None:
            raise ProviderUnavailable(
                "OpenAI API key is not configured."
            )

        start_time = time.perf_counter()

        try:
            response = await self.client.chat.completions.create(
                model=PUBLIC_MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

        except (
            APIError,
            APIConnectionError,
            APITimeoutError,
            RateLimitError,
        ) as exc:
            raise ProviderUnavailable(
                "Public OpenAI provider is unavailable."
            ) from exc

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        return ProviderResponse(
            response=response.choices[0].message.content or "",
            provider="public",
            latency_ms=latency_ms,
        )