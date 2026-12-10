from google import genai

from config.settings import (
    GOOGLE_API_KEY,
    GEMINI_MODEL_NAME
)

client = genai.Client(
    api_key=GOOGLE_API_KEY
)


def generate_content(
    prompt: str,
    model_name: str = None
) -> str:

    selected_model = (
        model_name
        if model_name is not None
        else GEMINI_MODEL_NAME
    )

    response = client.models.generate_content(
        model=selected_model,
        contents=prompt
    )

    return response.text