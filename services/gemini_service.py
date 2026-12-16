from google import genai
from google.genai import types
from google.genai.errors import APIError

from config.settings import GOOGLE_API_KEY


class GeminiError(RuntimeError):
    pass


def is_gemini_api_key_configured():
    return bool(GOOGLE_API_KEY and GOOGLE_API_KEY.strip())


def generate_gemini_content(prompt, model, include_metrics=False):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Gemini requests require a non-empty text prompt.")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Gemini requests require a model name.")
    if not is_gemini_api_key_configured():
        raise GeminiError(
            "The Google API key is missing. Set GOOGLE_API_KEY in your environment or .env file."
        )

    client = genai.Client(api_key=GOOGLE_API_KEY)
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0)
        )
    except APIError as error:
        raise GeminiError(f"Gemini generation failed: {error}") from error

    generated_text = response.text
    if not isinstance(generated_text, str) or not generated_text.strip():
        raise GeminiError("Gemini response did not contain generated text.")

    if include_metrics:
        usage = getattr(response, "usage_metadata", None)
        input_tokens = getattr(usage, "prompt_token_count", None)
        output_tokens = getattr(usage, "candidates_token_count", None)
        return {
            "text": generated_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "provider_duration_ms": None
        }

    return generated_text
