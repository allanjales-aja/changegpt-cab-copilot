from google import genai

from config.settings import (
    GOOGLE_API_KEY
)


client = genai.Client(
    api_key=GOOGLE_API_KEY
)


def generate_embedding(
    text
):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return response.embeddings[0].values