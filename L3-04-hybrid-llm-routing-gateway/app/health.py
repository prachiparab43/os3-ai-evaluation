import httpx

from app.config import OLLAMA_BASE_URL


async def check_local_provider() -> str:
    """
    Check whether the local Ollama provider is running.

    Ollama exposes /api/tags as a lightweight endpoint,
    so we use it instead of generating a response.
    """

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"{OLLAMA_BASE_URL}/api/tags"
            )

            response.raise_for_status()

        return "healthy"

    except (httpx.HTTPError, httpx.RequestError):
        return "unhealthy"


async def check_public_provider() -> str:
    """
    Check the public provider.

    This project currently uses MockPublicProvider, so the
    mock provider is always available as long as the gateway
    process is running.

    A real OpenAI implementation can replace this later with
    an authenticated API health check.
    """

    return "healthy"


async def get_health_status() -> dict:
    """
    Return the health status of the gateway and both providers.
    """

    local_status = await check_local_provider()
    public_status = await check_public_provider()

    return {
        "gateway": "ok",
        "local_provider": local_status,
        "public_provider": public_status,
    }
