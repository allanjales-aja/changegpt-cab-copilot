import csv
import math
import os


MODEL_PRICING_CSV = "evaluation/model_pricing.csv"


def _is_finite_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _read_token_count(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value >= 0:
        return value
    return None


def _estimate_tokens(text):
    if not text:
        return 0
    return math.ceil(len(text) / 4)


def _load_price(provider, model):
    if not os.path.exists(MODEL_PRICING_CSV):
        return None, None, "Price sheet not found"

    with open(MODEL_PRICING_CSV, "r", encoding="utf-8", newline="") as file:
        prices = list(csv.DictReader(file))

    matching = [
        row for row in prices
        if row.get("provider") == provider
        and row.get("model") in (model, "*")
    ]
    matching.sort(key=lambda row: row.get("model") == "*")

    for row in matching:
        try:
            input_price = float(row["input_price_usd_per_million"])
            output_price = float(row["output_price_usd_per_million"])
        except (KeyError, TypeError, ValueError):
            continue
        if input_price >= 0 and output_price >= 0:
            source = row.get("pricing_source") or "Configured model pricing"
            return input_price, output_price, source

    return None, None, "Price not configured"


def get_model_pricing(provider, model):
    return _load_price(provider, model)


def calculate_estimated_cost(
    input_tokens,
    output_tokens,
    input_price,
    output_price
):
    if (
        not isinstance(input_tokens, int)
        or not isinstance(output_tokens, int)
        or isinstance(input_tokens, bool)
        or isinstance(output_tokens, bool)
        or input_price is None
        or output_price is None
    ):
        return None
    return round(
        (input_tokens * input_price + output_tokens * output_price) / 1_000_000,
        10
    )


def collect_benchmark_metrics(
    prompt,
    generation,
    measured_latency_ms,
    provider,
    model
):
    if isinstance(generation, str):
        response = {"text": generation}
    elif isinstance(generation, dict):
        response = generation
    else:
        raise TypeError("Generation response must be text or a metadata dictionary.")

    text = response.get("text")
    if not isinstance(text, str):
        raise ValueError("Generation response did not contain text.")

    input_tokens = _read_token_count(response.get("input_tokens"))
    output_tokens = _read_token_count(response.get("output_tokens"))
    estimated_input = input_tokens is None
    estimated_output = output_tokens is None
    if estimated_input:
        input_tokens = _estimate_tokens(prompt)
    if estimated_output:
        output_tokens = _estimate_tokens(text)

    if estimated_input and estimated_output:
        token_usage_source = "estimated_chars_div_4"
    elif estimated_input or estimated_output:
        token_usage_source = "mixed_provider_and_estimate"
    else:
        token_usage_source = "provider_reported"

    latency_ms = response.get("latency_ms")
    if not _is_finite_number(latency_ms) or latency_ms < 0:
        latency_ms = measured_latency_ms
    if not _is_finite_number(latency_ms) or latency_ms < 0:
        latency_ms = None

    provider_duration_ms = response.get("provider_duration_ms")
    if (
        not _is_finite_number(provider_duration_ms)
        or provider_duration_ms < 0
    ):
        provider_duration_ms = None
    duration_ms = (
        provider_duration_ms
        if provider_duration_ms is not None
        else latency_ms
    )

    input_price, output_price, pricing_source = _load_price(provider, model)
    estimated_cost = calculate_estimated_cost(
        input_tokens,
        output_tokens,
        input_price,
        output_price
    )
    cost_status = "unpriced"
    if estimated_cost is not None:
        cost_status = "estimated_from_configured_rates"

    return {
        "text": text,
        "latency_ms": (
            round(float(latency_ms), 3)
            if latency_ms is not None
            else None
        ),
        "duration_ms": (
            round(float(duration_ms), 3)
            if _is_finite_number(duration_ms)
            else None
        ),
        "provider_duration_ms": (
            round(float(provider_duration_ms), 3)
            if provider_duration_ms is not None
            else None
        ),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "token_usage_source": token_usage_source,
        "input_price_usd_per_million": input_price,
        "output_price_usd_per_million": output_price,
        "estimated_cost_usd": estimated_cost,
        "cost_status": cost_status,
        "pricing_source": pricing_source
    }
