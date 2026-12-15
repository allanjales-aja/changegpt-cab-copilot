import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services import benchmark_history_service


class BenchmarkHistoryTests(unittest.TestCase):
    def test_builds_csv_from_legacy_history_and_summarizes_providers(self):
        with tempfile.TemporaryDirectory() as directory:
            results_dir = Path(directory) / "results"
            results_dir.mkdir()
            csv_path = results_dir / "benchmark_history.csv"
            (results_dir / "benchmark_old.json").write_text(
                json.dumps({
                    "timestamp": "2026-01-01T00:00:00",
                    "results": [{
                        "scenario": "database_change",
                        "provider": "ollama",
                        "model": "local-model",
                        "expected_level": "High",
                        "obtained_level": "High",
                        "expected_score_range": "7-8",
                        "obtained_score": 8,
                        "benchmark_pass": True,
                        "level_pass": True,
                        "score_pass": True,
                        "output_format_pass": True
                    }]
                }),
                encoding="utf-8"
            )

            with (
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_RESULTS_DIR",
                    str(results_dir)
                ),
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_HISTORY_CSV",
                    str(csv_path)
                )
            ):
                rows = benchmark_history_service.load_benchmark_history()
                provider_summary = (
                    benchmark_history_service.summarize_benchmark_history(rows)
                )
                governance_summary = (
                    benchmark_history_service.summarize_governance_consistency(
                        rows
                    )
                )

            self.assertTrue(csv_path.exists())
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["provider"], "ollama")
            self.assertEqual(rows[0]["input_tokens"], "")
            self.assertEqual(rows[0]["framework_pass"], "")
            self.assertEqual(
                provider_summary[0]["benchmark_pass_rate_percent"],
                100
            )
            self.assertIsNone(provider_summary[0]["average_latency_ms"])
            self.assertEqual(
                governance_summary[0]["risk_level_agreement_percent"],
                100
            )
            self.assertIsNone(
                governance_summary[0]["framework_compliance_percent"]
            )

    def test_saves_run_metrics_to_matrix_and_compares_providers(self):
        with tempfile.TemporaryDirectory() as directory:
            results_dir = Path(directory) / "results"
            csv_path = results_dir / "benchmark_history.csv"
            result = {
                "scenario": "database_change",
                "provider": "groq",
                "model": "model-a",
                "expected_level": "High",
                "obtained_level": "High",
                "expected_score_range": "7-8",
                "obtained_score": 8,
                "benchmark_pass": True,
                "level_pass": True,
                "score_pass": True,
                "output_format_pass": True,
                "framework_pass": True,
                "framework_validation": {
                    "overall_pass": True,
                    "required_sections": {"passed": True},
                    "risk_classification": {"passed": True},
                    "policy_alignment": True,
                    "scoring_model": True
                },
                "latency_ms": 120,
                "duration_ms": 100,
                "provider_duration_ms": 90,
                "input_tokens": 20,
                "output_tokens": 15,
                "total_tokens": 35,
                "token_usage_source": "provider_reported",
                "estimated_cost_usd": 0.0001,
                "cost_status": "estimated_from_configured_rates"
            }

            with (
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_RESULTS_DIR",
                    str(results_dir)
                ),
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_HISTORY_CSV",
                    str(csv_path)
                )
            ):
                benchmark_history_service.save_benchmark_results([result])
                rows = benchmark_history_service.load_benchmark_history()

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["latency_ms"], "120")
            self.assertEqual(rows[0]["total_tokens"], "35")
            self.assertEqual(rows[0]["framework_pass"], "True")
            self.assertEqual(rows[0]["policy_alignment_pass"], "True")

    def test_governance_summary_reports_cross_provider_level_and_score_agreement(self):
        rows = [
            {
                "scenario": "database_change",
                "provider": "ollama",
                "model": "model-a",
                "obtained_level": "High",
                "obtained_score": "8",
                "framework_pass": "true"
            },
            {
                "scenario": "database_change",
                "provider": "groq",
                "model": "model-b",
                "obtained_level": "Critical",
                "obtained_score": "9",
                "framework_pass": "false"
            }
        ]

        summary = benchmark_history_service.summarize_governance_consistency(
            rows
        )[0]

        self.assertEqual(summary["providers"], 2)
        self.assertEqual(summary["risk_level_agreement_percent"], 50)
        self.assertEqual(summary["risk_score_agreement_percent"], 50)
        self.assertEqual(summary["risk_score_range"], 1)
        self.assertEqual(summary["framework_compliance_percent"], 50)

    def test_reprices_saved_tokens_when_rate_sheet_is_updated(self):
        with tempfile.TemporaryDirectory() as directory:
            results_dir = Path(directory) / "results"
            csv_path = results_dir / "benchmark_history.csv"
            pricing_path = Path(directory) / "pricing.csv"
            pricing_path.write_text(
                "provider,model,input_price_usd_per_million,"
                "output_price_usd_per_million,pricing_source\n"
                "groq,model-a,2,4,updated pricing\n",
                encoding="utf-8"
            )
            result = {
                "scenario": "database_change",
                "provider": "groq",
                "model": "model-a",
                "input_tokens": 20,
                "output_tokens": 15,
                "estimated_cost_usd": None,
                "cost_status": "unpriced"
            }

            with (
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_RESULTS_DIR",
                    str(results_dir)
                ),
                patch.object(
                    benchmark_history_service,
                    "BENCHMARK_HISTORY_CSV",
                    str(csv_path)
                ),
                patch(
                    "services.benchmark_metrics_service.MODEL_PRICING_CSV",
                    str(pricing_path)
                )
            ):
                benchmark_history_service.save_benchmark_results([result])
                rows = benchmark_history_service.load_benchmark_history()

        self.assertEqual(rows[0]["estimated_cost_usd"], "0.0001")
        self.assertEqual(
            rows[0]["cost_status"],
            "estimated_from_configured_rates"
        )

    def test_summarizes_average_tokens_cost_and_latency_per_minute(self):
        rows = [
            {
                "duration_ms": "60000",
                "total_tokens": "900",
                "estimated_cost_usd": "0.009",
                "latency_ms": "50000"
            },
            {
                "duration_ms": "30000",
                "input_tokens": "300",
                "output_tokens": "300",
                "estimated_cost_usd": "0.006",
                "latency_ms": "40000"
            },
            {
                "duration_ms": "",
                "total_tokens": "1000",
                "estimated_cost_usd": "0.01",
                "latency_ms": "1000"
            }
        ]

        summary = benchmark_history_service.summarize_request_rate_metrics(
            rows
        )

        self.assertEqual(summary["average_tokens_per_minute"], 1050)
        self.assertEqual(summary["token_rate_samples"], 2)
        self.assertEqual(
            summary["estimated_cost_per_minute_usd"],
            0.0105
        )
        self.assertEqual(summary["priced_rate_samples"], 2)
        self.assertEqual(summary["average_request_latency_ms"], 45000)
        self.assertEqual(summary["latency_samples"], 2)

    def test_summarizes_token_and_cost_totals_per_complete_benchmark_run(self):
        rows = [
            {
                "run_id": "run-1",
                "total_tokens": "100",
                "estimated_cost_usd": "0.001"
            },
            {
                "run_id": "run-1",
                "total_tokens": "200",
                "estimated_cost_usd": "0.002"
            },
            {
                "run_id": "run-2",
                "input_tokens": "300",
                "output_tokens": "100",
                "estimated_cost_usd": "0.003"
            },
            {
                "run_id": "run-2",
                "total_tokens": "200",
                "estimated_cost_usd": "0.002"
            },
            {
                "run_id": "run-3",
                "total_tokens": "500",
                "estimated_cost_usd": ""
            }
        ]

        summary = benchmark_history_service.summarize_benchmark_execution_metrics(
            rows
        )

        self.assertEqual(summary["average_tokens_per_run"], 466.67)
        self.assertEqual(summary["token_run_samples"], 3)
        self.assertEqual(summary["average_cost_per_run_usd"], 0.004)
        self.assertEqual(summary["priced_run_samples"], 2)


if __name__ == "__main__":
    unittest.main()
