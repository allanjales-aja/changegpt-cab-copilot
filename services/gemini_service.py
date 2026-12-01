from google import genai

from config.settings import (
    GOOGLE_API_KEY,
    MODEL_NAME
)

client = genai.Client(
    api_key=GOOGLE_API_KEY
)


def generate_content(prompt: str) -> str:

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text