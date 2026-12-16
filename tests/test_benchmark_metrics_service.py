import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services.benchmark_metrics_service import collect_benchmark_metrics


class BenchmarkMetricsTests(unittest.TestCase):
    def test_uses_provider_token_counts_and_configured_rates(self):
        with tempfile.TemporaryDirectory() as directory:
            pricing_path = Path(directory) / "pricing.csv"
            with pricing_path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "provider",
                        "model",
                        "input_price_usd_per_million",
                        "output_price_usd_per_million",
                        "pricing_source"
                    ]
                )
                writer.writeheader()
                writer.writerow({
                    "provider": "groq",
                    "model": "sample-model",
                    "input_price_usd_per_million": "2",
                    "output_price_usd_per_million": "4",
                    "pricing_source": "test pricing"
                })

            with patch(
                "services.benchmark_metrics_service.MODEL_PRICING_CSV",
                str(pricing_path)
            ):
                result = collect_benchmark_metrics(
                    "prompt text",
                    {
                        "text": "generated response",
                        "input_tokens": 20,
                        "output_tokens": 10,
                        "provider_duration_ms": 12.5
                    },
                    30,
                    "groq",
                    "sample-model"
                )

        self.assertEqual(result["input_tokens"], 20)
        self.assertEqual(result["output_tokens"], 10)
        self.assertEqual(result["total_tokens"], 30)
        self.assertEqual(result["token_usage_source"], "provider_reported")
        self.assertEqual(result["latency_ms"], 30)
        self.assertEqual(result["duration_ms"], 12.5)
        self.assertEqual(result["estimated_cost_usd"], 0.00008)
        self.assertEqual(
            result["cost_status"],
            "estimated_from_configured_rates"
        )

    def test_estimates_missing_usage_and_leaves_unknown_cost_unpriced(self):
        with tempfile.TemporaryDirectory() as directory:
            pricing_path = Path(directory) / "pricing.csv"
            pricing_path.write_text(
                "provider,model,input_price_usd_per_million,"
                "output_price_usd_per_million,pricing_source\n",
                encoding="utf-8"
            )
            with patch(
                "services.benchmark_metrics_service.MODEL_PRICING_CSV",
                str(pricing_path)
            ):
                result = collect_benchmark_metrics(
                    "12345678",
                    "abcdefgh",
                    15.25,
                    "puter",
                    "unknown-model"
                )

        self.assertEqual(result["input_tokens"], 2)
        self.assertEqual(result["output_tokens"], 2)
        self.assertEqual(
            result["token_usage_source"],
            "estimated_chars_div_4"
        )
        self.assertEqual(result["latency_ms"], 15.25)
        self.assertEqual(result["duration_ms"], 15.25)
        self.assertIsNone(result["estimated_cost_usd"])
        self.assertEqual(result["cost_status"], "unpriced")


if __name__ == "__main__":
    unittest.main()
