import time

from fastapi import FastAPI, HTTPException

from app.models import GenerateRequest, GenerateResponse
from app.router import Router
from app.health import get_health_status
from app.logger import logger
from app.metrics import Metrics

from app.providers.base import ProviderUnavailable
from app.providers.local_provider import LocalProvider
from app.providers.mock_public_provider import MockPublicProvider


app = FastAPI(
    title="Hybrid LLM Gateway",
    description="Routes requests between local and public LLM providers.",
    version="1.0.0",
)


# --------------------------------------------------
# PROVIDERS
# --------------------------------------------------

local_provider = LocalProvider()
public_provider =MockPublicProvider()


# --------------------------------------------------
# ROUTER
# --------------------------------------------------

router = Router(
    local_provider=local_provider,
    public_provider=public_provider,
)


# --------------------------------------------------
# METRICS
# --------------------------------------------------

metrics = Metrics()


# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
async def root():
    return {
        "message": "Hybrid LLM Gateway is running"
    }


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/health")
async def health():
    return await get_health_status()


# --------------------------------------------------
# LATENCY
# --------------------------------------------------

@app.get("/latency")
async def latency():
    return router.get_latency_stats()


# --------------------------------------------------
# METRICS
# --------------------------------------------------

@app.get("/metrics")
async def metrics_endpoint():
    return metrics.get_metrics()


# --------------------------------------------------
# GENERATE
# --------------------------------------------------

@app.post(
    "/generate",
    response_model=GenerateResponse
)
async def generate(request: GenerateRequest):

    start_time = time.perf_counter()

    # --------------------------------------------------
    # ROUTING DECISION
    # --------------------------------------------------

    try:
        decision = router.choose_provider(
            prompt=request.prompt,
            policy=request.policy,
            privacy=request.privacy,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    logger.info(
        "Routing decision | policy=%s | provider=%s | reason=%s",
        request.policy,
        decision.provider,
        decision.reason,
    )

    fallback_used = False

    # --------------------------------------------------
    # PROVIDER EXECUTION
    # --------------------------------------------------

    try:

        # ----------------------------------------------
        # LOCAL PROVIDER
        # ----------------------------------------------

        if decision.provider == "local":

            try:

                result = await local_provider.generate(
                    request.prompt
                )

            except ProviderUnavailable:

                if request.policy == "availability":

                    logger.warning(
                        "Local provider unavailable. "
                        "Falling back to public provider."
                    )

                    result = await public_provider.generate(
                        request.prompt
                    )

                    fallback_used = True

                else:
                    raise

        # ----------------------------------------------
        # PUBLIC PROVIDER
        # ----------------------------------------------

        else:

            try:

                result = await public_provider.generate(
                    request.prompt
                )

            except ProviderUnavailable:

                if request.policy == "availability":

                    logger.warning(
                        "Public provider unavailable. "
                        "Falling back to local provider."
                    )

                    result = await local_provider.generate(
                        request.prompt
                    )

                    fallback_used = True

                else:
                    raise

    # --------------------------------------------------
    # BOTH PROVIDERS FAILED
    # --------------------------------------------------

    except ProviderUnavailable as exc:

        raise HTTPException(
            status_code=503,
            detail="Both LLM providers are unavailable.",
        ) from exc

    # --------------------------------------------------
    # LATENCY CALCULATION
    # --------------------------------------------------

    total_latency_ms = (
        time.perf_counter() - start_time
    ) * 1000

    # --------------------------------------------------
    # RECORD LATENCY
    # --------------------------------------------------

    router.record_latency(
        provider=result.provider,
        latency_ms=total_latency_ms,
    )

    # --------------------------------------------------
    # RECORD METRICS
    # --------------------------------------------------

    metrics.record_request(
        provider=result.provider,
        latency_ms=total_latency_ms,
        fallback_used=fallback_used,
    )

    # --------------------------------------------------
    # RESPONSE
    # --------------------------------------------------

    return GenerateResponse(
        response=result.response,
        provider_used=result.provider,
        fallback_used=fallback_used,
        latency_ms=round(
            total_latency_ms,
            2
        ),
    )