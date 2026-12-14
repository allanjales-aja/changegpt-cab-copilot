import unittest

from services.groq_model_catalog import (
    GROQ_MODEL_IDS,
    GROQ_MODEL_LABELS,
    GROQ_MODELS,
    choose_random_groq_model
)


class GroqModelCatalogTests(unittest.TestCase):
    def test_catalog_contains_free_text_models_for_assessments(self):
        self.assertEqual(
            GROQ_MODEL_IDS,
            ("qwen/qwen3.8-27b",)
        )
        self.assertEqual(len(GROQ_MODELS), 1)

    def test_every_model_has_a_display_label(self):
        self.assertEqual(set(GROQ_MODEL_IDS), set(GROQ_MODEL_LABELS))

    def test_random_selection_returns_a_catalog_model(self):
        self.assertIn(choose_random_groq_model(), GROQ_MODEL_IDS)


if __name__ == "__main__":
    unittest.main()
