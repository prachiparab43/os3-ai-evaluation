import os
from dotenv import load_dotenv

load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

ROUTING_POLICY = os.getenv(
    "ROUTING_POLICY",
    "availability"
)

LOCAL_MODEL_NAME = os.getenv(
    "LOCAL_MODEL_NAME",
    "llama3.2"
)

PUBLIC_MODEL_NAME = os.getenv(
    "PUBLIC_MODEL_NAME",
    "gpt-4o-mini"
)