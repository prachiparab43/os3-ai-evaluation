from pydantic import BaseModel, Field
from typing import Literal


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    policy: Literal[
        "privacy",
        "cost",
        "latency",
        "availability"
    ] | None = None
    privacy: Literal["standard", "sensitive"] = "standard"


class GenerateResponse(BaseModel):
    response: str
    provider_used: Literal["local", "public"]
    fallback_used: bool
    latency_ms: float