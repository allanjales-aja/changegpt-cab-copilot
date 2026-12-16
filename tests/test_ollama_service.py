import json
import unittest
from unittest.mock import Mock, patch

from services.ollama_service import (
    OllamaError,
    choose_random_ollama_model,
    generate_ollama_content,
    list_ollama_models,
    parse_ollama_list
)


OLLAMA_LIST_OUTPUT = """NAME               ID              SIZE      MODIFIED
gemma2:9b          ff02c3702f32    5.4 GB    13 hours ago
qwen3:8b           500a1f067a9f    5.2 GB    14 hours ago
"""


class OllamaServiceTests(unittest.TestCase):
    def test_parses_model_tags_from_ollama_list_output(self):
        self.assertEqual(
            parse_ollama_list(OLLAMA_LIST_OUTPUT),
            ["gemma2:9b", "qwen3:8b"]
        )

    def test_rejects_empty_model_list(self):
        with self.assertRaises(OllamaError):
            parse_ollama_list("NAME ID SIZE MODIFIED\n")

    def test_selects_one_of_the_installed_models(self):
        self.assertIn(
            choose_random_ollama_model(["gemma2:9b", "qwen3:8b"]),
            ["gemma2:9b", "qwen3:8b"]
        )

    @patch("services.ollama_service.subprocess.run")
    def test_lists_models_using_local_ollama_cli(self, run):
        run.return_value = Mock(
            returncode=0,
            stdout=OLLAMA_LIST_OUTPUT,
            stderr=""
        )

        self.assertEqual(
            list_ollama_models(),
            ["gemma2:9b", "qwen3:8b"]
        )
        run.assert_called_once_with(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            check=False,
            timeout=15
        )

    @patch("services.ollama_service.urlopen")
    def test_sends_generation_request_to_local_api(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "response": "Assessment result"
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        result = generate_ollama_content(
            "Evaluate this change.",
            "qwen3:8b"
        )

        self.assertEqual(result, "Assessment result")
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "http://localhost:11434/api/generate"
        )
        self.assertEqual(
            json.loads(request.data),
            {
                "model": "qwen3:8b",
                "prompt": "Evaluate this change.",
                "stream": False,
                "options": {"temperature": 0}
            }
        )

    @patch("services.ollama_service.urlopen")
    def test_returns_local_token_and_duration_metrics(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "response": "Assessment result",
            "prompt_eval_count": 12,
            "eval_count": 7,
            "total_duration": 2_500_000
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        result = generate_ollama_content(
            "Evaluate this change.",
            "qwen3:8b",
            include_metrics=True
        )

        self.assertEqual(result["text"], "Assessment result")
        self.assertEqual(result["input_tokens"], 12)
        self.assertEqual(result["output_tokens"], 7)
        self.assertEqual(result["provider_duration_ms"], 2.5)

    def test_rejects_empty_prompt_before_request(self):
        with self.assertRaises(ValueError):
            generate_ollama_content("  ", "qwen3:8b")


if __name__ == "__main__":
    unittest.main()
