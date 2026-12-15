import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config.settings import GROQ_API_KEY


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_REQUEST_TIMEOUT = 600
GROQ_MAX_COMPLETION_TOKENS = 1024
GROQ_USER_AGENT = "ChangeGPT-CAB-Copilot/0.1"
GROQ_MAX_RATE_LIMIT_RETRIES = 3
GROQ_MAX_RATE_LIMIT_WAIT = 60


class GroqError(RuntimeError):
    pass


def _rate_limit_retry_delay(error, details, attempt):
    retry_after = error.headers.get("Retry-After") if error.headers else None
    if retry_after:
        try:
            return float(retry_after)
        except ValueError:
            pass

    retry_match = re.search(
        r"try again in\s+(\d+(?:\.\d+)?)\s*s",
        details,
        re.IGNORECASE
    )
    if retry_match:
        return float(retry_match.group(1))

    return float(2 ** attempt)


def is_groq_api_key_configured():
    return bool(GROQ_API_KEY and GROQ_API_KEY.strip())


def generate_groq_content(prompt, model, include_metrics=False):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Groq requests require a non-empty text prompt.")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Groq requests require a model name.")
    if not is_groq_api_key_configured():
        raise GroqError(
            "The Groq API key is missing. Set GROQ_API_KEY in your environment or .env file."
        )

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "temperature": 0,
        "max_completion_tokens": GROQ_MAX_COMPLETION_TOKENS
    }
    if model == "qwen/qwen3.8-27b":
        payload["reasoning_effort"] = "none"

    payload = json.dumps(payload).encode("utf-8")
    request = Request(
        GROQ_API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": GROQ_USER_AGENT
        },
        method="POST"
    )

    for attempt in range(GROQ_MAX_RATE_LIMIT_RETRIES + 1):
        try:
            with urlopen(request, timeout=GROQ_REQUEST_TIMEOUT) as response:
                result = json.loads(response.read().decode("utf-8"))
            break
        except HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            if error.code == 429:
                if attempt == GROQ_MAX_RATE_LIMIT_RETRIES:
                    raise GroqError(
                        "Groq rate limit remained exceeded after "
                        f"{GROQ_MAX_RATE_LIMIT_RETRIES} retries: {details or error.reason}"
                    ) from error

                retry_delay = _rate_limit_retry_delay(
                    error,
                    details,
                    attempt
                )
                if retry_delay > GROQ_MAX_RATE_LIMIT_WAIT:
                    raise GroqError(
                        f"Groq rate limit requires waiting {retry_delay:g} seconds; "
                        "retry the benchmark after the limit resets."
                    ) from error
                time.sleep(retry_delay + 0.5)
                continue
            if error.code == 403 and "1010" in details:
                raise GroqError(
                    "Groq access was blocked by Cloudflare (error 1010). "
                    "The request now identifies this app with a descriptive User-Agent; "
                    "restart the app and retry. If the block continues, contact Groq support."
                ) from error
            raise GroqError(
                f"Groq returned HTTP {error.code}: {details or error.reason}"
            ) from error
        except URLError as error:
            raise GroqError(
                f"Could not connect to the Groq API: {error.reason}"
            ) from error
        except TimeoutError as error:
            raise GroqError(
                f"Groq did not complete the request within {GROQ_REQUEST_TIMEOUT} seconds."
            ) from error
        except json.JSONDecodeError as error:
            raise GroqError("Groq returned an invalid JSON response.") from error

    if not isinstance(result, dict):
        raise GroqError("Groq returned an unexpected response.")
    if result.get("error"):
        raise GroqError(f"Groq generation failed: {result['error']}")

    choices = result.get("choices")
    if not isinstance(choices, list) or not choices:
        raise GroqError("Groq response did not contain a completion.")
    choice = choices[0]
    if not isinstance(choice, dict):
        raise GroqError("Groq returned an unexpected completion.")
    if choice.get("finish_reason") == "length":
        raise GroqError(
            "Groq stopped at the 1,024-token output limit; the assessment may be incomplete."
        )
    message = choice.get("message")
    generated_text = message.get("content") if isinstance(message, dict) else None
    if not isinstance(generated_text, str) or not generated_text.strip():
        raise GroqError("Groq response did not contain generated text.")

    if include_metrics:
        usage = result.get("usage")
        if not isinstance(usage, dict):
            usage = {}
        return {
            "text": generated_text,
            "input_tokens": usage.get("prompt_tokens"),
            "output_tokens": usage.get("completion_tokens"),
            "provider_duration_ms": (
                usage["total_time"] * 1000
                if isinstance(usage.get("total_time"), (int, float))
                else None
            )
        }

    return generated_text
