import json
import os
import random
import subprocess
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_OLLAMA_HOST = "http://localhost:11434"
OLLAMA_REQUEST_TIMEOUT = 600


class OllamaError(RuntimeError):
    pass


def parse_ollama_list(output):
    lines = output.splitlines()
    if not lines:
        raise OllamaError("The Ollama model list is empty.")

    models = []
    for line in lines[1:]:
        fields = line.split()
        if fields:
            models.append(fields[0])

    if not models:
        raise OllamaError("No local Ollama models were found. Use `ollama list` to verify.")

    return models


def list_ollama_models():
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            check=False,
            timeout=15
        )
    except FileNotFoundError as error:
        raise OllamaError(
            "Ollama CLI was not found. Install Ollama and make sure `ollama` is on PATH."
        ) from error
    except subprocess.TimeoutExpired as error:
        raise OllamaError("The `ollama list` command timed out.") from error

    if result.returncode != 0:
        details = result.stderr.strip() or result.stdout.strip()
        raise OllamaError(
            f"`ollama list` failed: {details or 'unknown error'}"
        )

    return parse_ollama_list(result.stdout)


def choose_random_ollama_model(models):
    if not models:
        raise OllamaError("No local Ollama models are available to select.")
    return random.choice(models)


def generate_ollama_content(prompt, model, include_metrics=False):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Ollama requests require a non-empty text prompt.")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Ollama requests require a model name.")

    host = os.getenv("OLLAMA_HOST", DEFAULT_OLLAMA_HOST).rstrip("/")
    if not host.startswith(("http://", "https://")):
        host = f"http://{host}"
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0
        }
    }).encode("utf-8")
    request = Request(
        f"{host}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=OLLAMA_REQUEST_TIMEOUT) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise OllamaError(
            f"Ollama returned HTTP {error.code}: {details or error.reason}"
        ) from error
    except URLError as error:
        raise OllamaError(
            f"Could not connect to Ollama at {host}: {error.reason}"
        ) from error
    except TimeoutError as error:
        raise OllamaError(
            f"Ollama did not complete the request within {OLLAMA_REQUEST_TIMEOUT} seconds."
        ) from error
    except json.JSONDecodeError as error:
        raise OllamaError("Ollama returned an invalid JSON response.") from error

    if result.get("error"):
        raise OllamaError(f"Ollama generation failed: {result['error']}")

    generated_text = result.get("response")
    if not isinstance(generated_text, str):
        raise OllamaError("Ollama response did not contain generated text.")

    if include_metrics:
        return {
            "text": generated_text,
            "input_tokens": result.get("prompt_eval_count"),
            "output_tokens": result.get("eval_count"),
            "provider_duration_ms": (
                result["total_duration"] / 1_000_000
                if isinstance(result.get("total_duration"), (int, float))
                else None
            )
        }

    return generated_text
