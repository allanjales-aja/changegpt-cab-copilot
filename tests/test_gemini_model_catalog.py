import unittest

from services.gemini_model_catalog import (
    GEMINI_MODEL_IDS,
    GEMINI_MODEL_LABELS,
    GEMINI_MODELS,
    choose_random_gemini_model
)


class GeminiModelCatalogTests(unittest.TestCase):
    def test_catalog_contains_the_requested_models(self):
        self.assertEqual(
            GEMINI_MODEL_IDS,
            ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
        )
        self.assertEqual(len(GEMINI_MODELS), 2)

    def test_every_model_has_a_display_label(self):
        self.assertEqual(set(GEMINI_MODEL_IDS), set(GEMINI_MODEL_LABELS))

    def test_random_selection_returns_a_catalog_model(self):
        self.assertIn(choose_random_gemini_model(), GEMINI_MODEL_IDS)


if __name__ == "__main__":
    unittest.main()
