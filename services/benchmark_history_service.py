import csv
import json
import math
import os

from datetime import datetime

from services.benchmark_metrics_service import (
    calculate_estimated_cost,
    get_model_pricing
)


BENCHMARK_RESULTS_DIR = "evaluation/benchmark_results"
BENCHMARK_HISTORY_CSV = os.path.join(
    BENCHMARK_RESULTS_DIR,
    "benchmark_history.csv"
)
BENCHMARK_CSV_COLUMNS = [
    "run_id",
    "timestamp",
    "provider",
    "model",
    "scenario",
    "expected_level",
    "obtained_level",
    "expected_score_range",
    "obtained_score",
    "benchmark_pass",
    "level_pass",
    "score_pass",
    "output_format_pass",
    "framework_pass",
    "required_sections_pass",
    "risk_classification_pass",
    "policy_alignment_pass",
    "scoring_model_pass",
    "latency_ms",
    "duration_ms",
    "provider_duration_ms",
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "token_usage_source",
    "input_price_usd_per_million",
    "output_price_usd_per_million",
    "estimated_cost_usd",
    "cost_status",
    "pricing_source"
]


def _framework_check(validation, name):
    if not isinstance(validation, dict):
        return ""
    value = validation.get(name)
    if isinstance(value, dict):
        return value.get("passed", "")
    return value if isinstance(value, bool) else ""


def _benchmark_rows():
    if not os.path.exists(BENCHMARK_RESULTS_DIR):
        return []

    rows = []
    filenames = sorted(
        filename
        for filename in os.listdir(BENCHMARK_RESULTS_DIR)
        if filename.endswith(".json")
    )
    for filename in filenames:
        filepath = os.path.join(BENCHMARK_RESULTS_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as file:
            payload = json.load(file)

        timestamp = payload.get("timestamp", "")
        run_id = payload.get("run_id") or os.path.splitext(filename)[0]
        for result in payload.get("results", []):
            validation = result.get("framework_validation")
            provider = result.get("provider", "")
            model = result.get("model", "")
            input_tokens = result.get("input_tokens")
            output_tokens = result.get("output_tokens")
            input_price = result.get("input_price_usd_per_million")
            output_price = result.get("output_price_usd_per_million")
            estimated_cost = result.get("estimated_cost_usd")
            pricing_source = result.get("pricing_source", "")
            if (
                estimated_cost in (None, "")
                and isinstance(input_tokens, int)
                and isinstance(output_tokens, int)
            ):
                input_price, output_price, pricing_source = get_model_pricing(
                    provider,
                    model
                )
                estimated_cost = calculate_estimated_cost(
                    input_tokens,
                    output_tokens,
                    input_price,
                    output_price
                )
            rows.append({
                "run_id": run_id,
                "timestamp": timestamp,
                "provider": provider,
                "model": model,
                "scenario": result.get("scenario", ""),
                "expected_level": result.get("expected_level", ""),
                "obtained_level": result.get("obtained_level", ""),
                "expected_score_range": result.get("expected_score_range", ""),
                "obtained_score": result.get("obtained_score", ""),
                "benchmark_pass": result.get("benchmark_pass", ""),
                "level_pass": result.get("level_pass", ""),
                "score_pass": result.get("score_pass", ""),
                "output_format_pass": result.get("output_format_pass", ""),
                "framework_pass": result.get("framework_pass", ""),
                "required_sections_pass": _framework_check(
                    validation,
                    "required_sections"
                ),
                "risk_classification_pass": _framework_check(
                    validation,
                    "risk_classification"
                ),
                "policy_alignment_pass": _framework_check(
                    validation,
                    "policy_alignment"
                ),
                "scoring_model_pass": _framework_check(
                    validation,
                    "scoring_model"
                ),
                "latency_ms": result.get("latency_ms", ""),
                "duration_ms": result.get("duration_ms", ""),
                "provider_duration_ms": result.get("provider_duration_ms", ""),
                "input_tokens": input_tokens if input_tokens is not None else "",
                "output_tokens": output_tokens if output_tokens is not None else "",
                "total_tokens": result.get("total_tokens", ""),
                "token_usage_source": result.get("token_usage_source", ""),
                "input_price_usd_per_million": (
                    input_price if input_price is not None else ""
                ),
                "output_price_usd_per_million": (
                    output_price if output_price is not None else ""
                ),
                "estimated_cost_usd": (
                    estimated_cost if estimated_cost is not None else ""
                ),
                "cost_status": (
                    "estimated_from_configured_rates"
                    if estimated_cost is not None
                    else result.get("cost_status") or "unpriced"
                ),
                "pricing_source": pricing_source
            })
    return rows


def save_benchmark_results(results):

    os.makedirs(
        BENCHMARK_RESULTS_DIR,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = f"benchmark_{timestamp}.json"
    run_id = os.path.splitext(filename)[0]

    filepath = os.path.join(
        BENCHMARK_RESULTS_DIR,
        filename
    )

    payload = {
        "timestamp": datetime.now().isoformat(),
        "run_id": run_id,
        "results": results
    }

    with open(
        filepath,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            payload,
            file,
            indent=4,
            ensure_ascii=False
        )

    rebuild_benchmark_history_csv()
    return filepath


def rebuild_benchmark_history_csv():
    os.makedirs(BENCHMARK_RESULTS_DIR, exist_ok=True)
    rows = _benchmark_rows()
    with open(
        BENCHMARK_HISTORY_CSV,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=BENCHMARK_CSV_COLUMNS,
            extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)
    return BENCHMARK_HISTORY_CSV


def load_benchmark_history():
    csv_exists = os.path.exists(BENCHMARK_HISTORY_CSV)
    csv_modified = (
        os.path.getmtime(BENCHMARK_HISTORY_CSV)
        if csv_exists
        else 0
    )
    pricing_modified = (
        os.path.getmtime("evaluation/model_pricing.csv")
        if os.path.exists("evaluation/model_pricing.csv")
        else 0
    )
    results_modified = 0
    if os.path.exists(BENCHMARK_RESULTS_DIR):
        results_modified = max(
            (
                os.path.getmtime(os.path.join(BENCHMARK_RESULTS_DIR, filename))
                for filename in os.listdir(BENCHMARK_RESULTS_DIR)
                if filename.endswith(".json")
            ),
            default=0
        )
    if (
        not csv_exists
        or csv_modified < pricing_modified
        or csv_modified < results_modified
    ):
        rebuild_benchmark_history_csv()
    with open(
        BENCHMARK_HISTORY_CSV,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def summarize_benchmark_history(rows):
    groups = {}
    for row in rows:
        key = (row.get("provider", ""), row.get("model", ""))
        groups.setdefault(key, []).append(row)

    summaries = []
    for (provider, model), items in sorted(groups.items()):
        passed = [
            row for row in items
            if str(row.get("benchmark_pass", "")).lower() == "true"
        ]
        governance_known = [
            row for row in items
            if str(row.get("framework_pass", "")).lower() in ("true", "false")
        ]
        governance_passed = [
            row for row in governance_known
            if str(row.get("framework_pass")).lower() == "true"
        ]
        latencies = [
            float(row["latency_ms"])
            for row in items
            if row.get("latency_ms") not in ("", None)
        ]
        durations = [
            float(row["duration_ms"])
            for row in items
            if row.get("duration_ms") not in ("", None)
        ]
        provider_durations = [
            float(row["provider_duration_ms"])
            for row in items
            if row.get("provider_duration_ms") not in ("", None)
        ]
        token_counts = [
            int(row["total_tokens"])
            for row in items
            if row.get("total_tokens") not in ("", None)
        ]
        priced = [
            float(row["estimated_cost_usd"])
            for row in items
            if row.get("estimated_cost_usd") not in ("", None)
        ]
        summaries.append({
            "provider": provider,
            "model": model,
            "runs": len({row.get("run_id", "") for row in items}),
            "scenario_results": len(items),
            "benchmark_pass_rate_percent": round(
                len(passed) / len(items) * 100,
                1
            ) if items else None,
            "governance_consistency_percent": round(
                len(governance_passed) / len(governance_known) * 100,
                1
            ) if governance_known else None,
            "average_latency_ms": round(
                sum(latencies) / len(latencies),
                3
            ) if latencies else None,
            "average_duration_ms": round(
                sum(durations) / len(durations),
                3
            ) if durations else None,
            "average_provider_duration_ms": round(
                sum(provider_durations) / len(provider_durations),
                3
            ) if provider_durations else None,
            "total_tokens": sum(token_counts) if token_counts else None,
            "estimated_cost_usd": round(sum(priced), 10) if priced else None,
            "priced_scenario_results": len(priced)
        })
    return summaries


def summarize_request_rate_metrics(rows):
    token_rates = []
    cost_rates = []
    latencies = []

    for row in rows:
        try:
            duration_ms = float(row.get("duration_ms", ""))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(duration_ms) or duration_ms <= 0:
            continue

        try:
            total_tokens = float(row.get("total_tokens", ""))
        except (TypeError, ValueError):
            try:
                total_tokens = (
                    float(row.get("input_tokens", ""))
                    + float(row.get("output_tokens", ""))
                )
            except (TypeError, ValueError):
                continue
        if not math.isfinite(total_tokens) or total_tokens < 0:
            continue

        duration_minutes = duration_ms / 60_000
        token_rates.append(total_tokens / duration_minutes)

        try:
            cost = float(row.get("estimated_cost_usd", ""))
        except (TypeError, ValueError):
            cost = None
        if cost is not None and math.isfinite(cost) and cost >= 0:
            cost_rates.append(cost / duration_minutes)

        try:
            latency_ms = float(row.get("latency_ms", ""))
        except (TypeError, ValueError):
            latency_ms = duration_ms
        if math.isfinite(latency_ms) and latency_ms >= 0:
            latencies.append(latency_ms)

    return {
        "average_tokens_per_minute": (
            round(sum(token_rates) / len(token_rates), 2)
            if token_rates
            else None
        ),
        "token_rate_samples": len(token_rates),
        "estimated_cost_per_minute_usd": (
            round(sum(cost_rates) / len(cost_rates), 10)
            if cost_rates
            else None
        ),
        "priced_rate_samples": len(cost_rates),
        "average_request_latency_ms": (
            round(sum(latencies) / len(latencies), 3)
            if latencies
            else None
        ),
        "latency_samples": len(latencies)
    }


def summarize_benchmark_execution_metrics(rows):
    runs = {}
    for row in rows:
        run_id = row.get("run_id")
        if run_id:
            runs.setdefault(run_id, []).append(row)

    token_totals = []
    cost_totals = []
    for run_rows in runs.values():
        run_tokens = []
        run_costs = []
        for row in run_rows:
            try:
                token_count = float(row.get("total_tokens", ""))
                if not math.isfinite(token_count) or token_count < 0:
                    token_count = None
            except (TypeError, ValueError):
                token_count = None
            if token_count is None:
                try:
                    input_tokens = float(row.get("input_tokens", ""))
                    output_tokens = float(row.get("output_tokens", ""))
                    token_count = input_tokens + output_tokens
                    if (
                        not math.isfinite(token_count)
                        or token_count < 0
                    ):
                        token_count = None
                except (TypeError, ValueError):
                    token_count = None
            if token_count is not None:
                run_tokens.append(token_count)

            try:
                cost = float(row.get("estimated_cost_usd", ""))
            except (TypeError, ValueError):
                cost = None
            if cost is not None and math.isfinite(cost) and cost >= 0:
                run_costs.append(cost)

        if len(run_tokens) == len(run_rows):
            token_totals.append(sum(run_tokens))
        if len(run_costs) == len(run_rows):
            cost_totals.append(sum(run_costs))

    return {
        "average_tokens_per_run": (
            round(sum(token_totals) / len(token_totals), 2)
            if token_totals
            else None
        ),
        "token_run_samples": len(token_totals),
        "average_cost_per_run_usd": (
            round(sum(cost_totals) / len(cost_totals), 10)
            if cost_totals
            else None
        ),
        "priced_run_samples": len(cost_totals)
    }


def summarize_governance_consistency(rows):
    scenarios = {}
    for row in rows:
        scenario = row.get("scenario", "")
        if scenario:
            scenarios.setdefault(scenario, []).append(row)

    summaries = []
    for scenario, items in sorted(scenarios.items()):
        levels = [
            row.get("obtained_level", "")
            for row in items
            if row.get("obtained_level")
        ]
        level_counts = {
            level: levels.count(level)
            for level in set(levels)
        }
        scores = [
            float(row["obtained_score"])
            for row in items
            if row.get("obtained_score") not in ("", None)
        ]
        score_counts = {
            score: scores.count(score)
            for score in set(scores)
        }
        framework_known = [
            row for row in items
            if str(row.get("framework_pass", "")).lower() in ("true", "false")
        ]
        framework_passed = [
            row for row in framework_known
            if str(row.get("framework_pass")).lower() == "true"
        ]
        summaries.append({
            "scenario": scenario,
            "providers": len({
                row.get("provider", "")
                for row in items
                if row.get("provider")
            }),
            "provider_models": len({
                (row.get("provider", ""), row.get("model", ""))
                for row in items
            }),
            "observations": len(items),
            "risk_level_agreement_percent": round(
                max(level_counts.values()) / len(levels) * 100,
                1
            ) if levels else None,
            "risk_score_agreement_percent": round(
                max(score_counts.values()) / len(scores) * 100,
                1
            ) if scores else None,
            "risk_score_min": min(scores) if scores else None,
            "risk_score_max": max(scores) if scores else None,
            "risk_score_range": (
                max(scores) - min(scores)
                if scores
                else None
            ),
            "framework_compliance_percent": round(
                len(framework_passed) / len(framework_known) * 100,
                1
            ) if framework_known else None,
            "framework_validated_observations": len(framework_known)
        })
    return summaries