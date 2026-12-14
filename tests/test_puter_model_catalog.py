import unittest

from services.puter_model_catalog import (
    PUTER_MODELS,
    PUTER_MODEL_IDS,
    PUTER_MODEL_LABELS,
    choose_random_puter_model
)


class PuterModelCatalogTests(unittest.TestCase):
    def test_catalog_has_twelve_distinct_providers_and_model_ids(self):
        self.assertEqual(len(PUTER_MODELS), 12)
        self.assertEqual(
            len({model["provider"] for model in PUTER_MODELS}),
            12
        )
        self.assertEqual(len(set(PUTER_MODEL_IDS)), 12)

    def test_reference_models_are_in_catalog(self):
        self.assertIn("openai/gpt-5.4-nano", PUTER_MODEL_IDS)
        self.assertIn("minimax/minimax-m3.1-flash", PUTER_MODEL_IDS)

    def test_every_model_has_a_display_label(self):
        self.assertEqual(set(PUTER_MODEL_IDS), set(PUTER_MODEL_LABELS))

    def test_random_selection_returns_a_catalog_model(self):
        self.assertIn(choose_random_puter_model(), PUTER_MODEL_IDS)

    def test_models_with_failed_or_rejected_results_are_excluded(self):
        excluded_models = {
            "meta/muse-ember-1.1:free",
            "reflection/beam-1.0-501b-a23b",
            "baidu/ernie-5.5-flash-preview",
            "thinkingmachines/inkling-2-mini",
            "kt/midm-k-3.0-pro",
            "anthropic/claude-haiku-5-5",
            "tencent/hy4-flash",
            "z-ai/glm-5.4",
            "stepfun/step-5",
            "moonshotai/kimi-k3.1-pro",
            "mistralai/mistral-large-4",
            "recursive/flint-v1.1:free",
            "sarvam/sarvam-105b-conversations",
            "unbiased/pareto-26.10-preview",
            "mindlab/macaron-v1.1-venti",
            "google/gemini-3.5-flash-lite",
            "qwen/qwen4-35b-a3b",
            "radixark/daisyrose-27b"
        }
        self.assertTrue(excluded_models.isdisjoint(PUTER_MODEL_IDS))


if __name__ == "__main__":
    unittest.main()
