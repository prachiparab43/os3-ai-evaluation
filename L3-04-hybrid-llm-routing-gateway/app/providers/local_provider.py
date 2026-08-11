import httpx

from app.providers.base import (
    LLMProvider,
    ProviderResult,
    ProviderUnavailable,
)


class LocalProvider(LLMProvider):

    def __init__(self):
        self.base_url = "http://localhost:11434"
        self.model = "llama3.2"

    async def generate(self, prompt: str) -> ProviderResult:

        try:
            async with httpx.AsyncClient(
                timeout=120.0
            ) as client:

                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                    },
                )

                response.raise_for_status()

                data = response.json()

                result = data.get("response")

                if not result:
                    raise ProviderUnavailable(
                        "Local provider returned an empty response."
                    )

                return ProviderResult(
                    response=result,
                    provider="local",
                )

        except (
            httpx.RequestError,
            httpx.HTTPStatusError,
            ValueError,
        ) as exc:

            raise ProviderUnavailable(
                f"Local Ollama provider unavailable: {exc}"
            ) from exc