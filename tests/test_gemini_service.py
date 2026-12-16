import unittest
from unittest.mock import Mock, patch

from services.gemini_service import (
    GeminiError,
    generate_gemini_content
)


class GeminiServiceTests(unittest.TestCase):
    @patch("services.gemini_service.genai.Client")
    def test_sends_generation_request_to_selected_model(self, client_factory):
        client = Mock()
        client.models.generate_content.return_value = Mock(
            text="Assessment result"
        )
        client_factory.return_value = client

        with patch("services.gemini_service.GOOGLE_API_KEY", "test-api-key"):
            result = generate_gemini_content(
                "Evaluate this change.",
                "gemini-3.5-flash-lite"
            )

        self.assertEqual(result, "Assessment result")
        client_factory.assert_called_once_with(api_key="test-api-key")
        request = client.models.generate_content.call_args.kwargs
        self.assertEqual(request["model"], "gemini-3.5-flash-lite")
        self.assertEqual(request["contents"], "Evaluate this change.")
        self.assertEqual(request["config"].temperature, 0)

    @patch("services.gemini_service.genai.Client")
    def test_returns_provider_usage_metrics(self, client_factory):
        client = Mock()
        client.models.generate_content.return_value = Mock(
            text="Assessment result",
            usage_metadata=Mock(
                prompt_token_count=14,
                candidates_token_count=8,
                total_token_count=22
            )
        )
        client_factory.return_value = client

        with patch("services.gemini_service.GOOGLE_API_KEY", "test-api-key"):
            result = generate_gemini_content(
                "Evaluate this change.",
                "gemini-3.5-flash-lite",
                include_metrics=True
            )

        self.assertEqual(result["text"], "Assessment result")
        self.assertEqual(result["input_tokens"], 14)
        self.assertEqual(result["output_tokens"], 8)

    def test_rejects_empty_prompt_before_request(self):
        with self.assertRaises(ValueError):
            generate_gemini_content("  ", "gemini-3.5-flash-lite")

    def test_reports_missing_api_key(self):
        with patch("services.gemini_service.GOOGLE_API_KEY", ""):
            with self.assertRaisesRegex(GeminiError, "GOOGLE_API_KEY"):
                generate_gemini_content(
                    "Evaluate this change.",
                    "gemini-3.5-flash-lite"
                )


if __name__ == "__main__":
    unittest.main()
