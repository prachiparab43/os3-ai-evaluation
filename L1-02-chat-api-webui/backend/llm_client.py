from google import genai

from config import GEMINI_API_KEY, MODEL_NAME


if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured")


client = genai.Client(api_key=GEMINI_API_KEY)


def get_llm_response(history):

    conversation = ""

    for message in history:
        role = message["role"]
        content = message["content"]

        if role == "user":
            conversation += f"User: {content}\n"

        elif role == "assistant":
            conversation += f"Assistant: {content}\n"

    conversation += "Assistant:"

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=conversation
    )

    return response.text