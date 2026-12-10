import unittest

from services.benchmark_service import evaluate_scenario


class BenchmarkScoringTests(unittest.TestCase):
    def setUp(self):
        self.scenario = {
            "scenario_name": "Production database change",
            "expected_risk_level": "High",
            "expected_score_min": 7,
            "expected_score_max": 9
        }

    def test_puter_model_result_is_scored_and_tagged(self):
        assessment = (
            "Risk Level:\nHigh\n\n"
            "Risk Score:\n8\n\n"
            "Business Impact:\nHigh\n\n"
            "CAB Opinion:\nReview required."
        )

        result = evaluate_scenario(
            self.scenario,
            assessment,
            provider="puter",
            model="gpt-5.4-nano"
        )

        self.assertTrue(result["benchmark_pass"])
        self.assertEqual(result["provider"], "puter")
        self.assertEqual(result["model"], "gpt-5.4-nano")

    def test_result_outside_expected_range_fails(self):
        assessment = (
            "Risk Level:\nHigh\n\n"
            "Risk Score:\n10\n\n"
            "Business Impact:\nHigh\n\n"
            "CAB Opinion:\nReview required."
        )

        result = evaluate_scenario(
            self.scenario,
            assessment,
            provider="puter",
            model="gpt-5.4-nano"
        )

        self.assertFalse(result["benchmark_pass"])
        self.assertFalse(result["score_pass"])


if __name__ == "__main__":
    unittest.main()
