import json
import unittest
from urllib.error import HTTPError
from unittest.mock import Mock, patch

from services.groq_service import (
    GroqError,
    generate_groq_content
)


class GroqServiceTests(unittest.TestCase):
    @patch("services.groq_service.urlopen")
    def test_sends_chat_completion_request(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": "Assessment result"}
            }]
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            result = generate_groq_content(
                "Evaluate this change.",
                "qwen/qwen3.8-27b"
            )

        self.assertEqual(result, "Assessment result")
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "https://api.groq.com/openai/v1/chat/completions"
        )
        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer test-api-key"
        )
        self.assertEqual(
            request.get_header("User-agent"),
            "ChangeGPT-CAB-Copilot/0.1"
        )
        self.assertEqual(
            json.loads(request.data),
            {
                "model": "qwen/qwen3.8-27b",
                "messages": [{
                    "role": "user",
                    "content": "Evaluate this change."
                }],
                "stream": False,
                "temperature": 0,
                "max_completion_tokens": 1024,
                "reasoning_effort": "none"
            }
        )

    @patch("services.groq_service.urlopen")
    def test_disables_reasoning_mode_for_qwen_to_reduce_token_use(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": "Assessment result"}
            }]
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            generate_groq_content(
                "Evaluate this change.",
                "qwen/qwen3.8-27b"
            )

        request = urlopen.call_args.args[0]
        self.assertEqual(
            json.loads(request.data)["reasoning_effort"],
            "none"
        )

    @patch("services.groq_service.urlopen")
    def test_returns_provider_usage_metrics(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": "Assessment result"}
            }],
            "usage": {
                "prompt_tokens": 15,
                "completion_tokens": 9,
                "total_time": 0.125
            }
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            result = generate_groq_content(
                "Evaluate this change.",
                "qwen/qwen3.8-27b",
                include_metrics=True
            )

        self.assertEqual(result["text"], "Assessment result")
        self.assertEqual(result["input_tokens"], 15)
        self.assertEqual(result["output_tokens"], 9)
        self.assertEqual(result["provider_duration_ms"], 125)

    def test_rejects_empty_prompt_before_request(self):
        with self.assertRaises(ValueError):
            generate_groq_content("  ", "qwen/qwen3.8-27b")

    def test_reports_missing_api_key(self):
        with patch("services.groq_service.GROQ_API_KEY", ""):
            with self.assertRaisesRegex(GroqError, "GROQ_API_KEY"):
                generate_groq_content(
                    "Evaluate this change.",
                    "qwen/qwen3.8-27b"
                )

    @patch("services.groq_service.time.sleep")
    @patch("services.groq_service.urlopen")
    def test_retries_rate_limit_after_provider_retry_delay(
        self,
        urlopen,
        sleep
    ):
        rate_limit = HTTPError(
            "https://api.groq.com/openai/v1/chat/completions",
            429,
            "Too Many Requests",
            {},
            None
        )
        rate_limit.read = Mock(
            return_value=(
                b'{"error":{"message":"Please try again in 5.46s."}}'
            )
        )
        response = Mock()
        response.read.return_value = json.dumps({
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": "Assessment result"}
            }]
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.side_effect = [rate_limit, context]

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            result = generate_groq_content(
                "Evaluate this change.",
                "qwen/qwen3.8-27b"
            )

        self.assertEqual(result, "Assessment result")
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(5.96)

    @patch("services.groq_service.urlopen")
    def test_explains_cloudflare_1010_access_block(self, urlopen):
        error = HTTPError(
            "https://api.groq.com/openai/v1/chat/completions",
            403,
            "Forbidden",
            {},
            None
        )
        error.read = Mock(return_value=b"error code: 1010")
        urlopen.side_effect = error

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            with self.assertRaisesRegex(GroqError, "Cloudflare \\(error 1010\\)"):
                generate_groq_content(
                    "Evaluate this change.",
                    "qwen/qwen3.8-27b"
                )

    @patch("services.groq_service.urlopen")
    def test_reports_when_output_reaches_token_limit(self, urlopen):
        response = Mock()
        response.read.return_value = json.dumps({
            "choices": [{
                "finish_reason": "length",
                "message": {"content": "Partial assessment"}
            }]
        }).encode("utf-8")
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        urlopen.return_value = context

        with patch("services.groq_service.GROQ_API_KEY", "test-api-key"):
            with self.assertRaisesRegex(GroqError, "incomplete"):
                generate_groq_content(
                    "Evaluate this change.",
                    "qwen/qwen3.8-27b"
                )


if __name__ == "__main__":
    unittest.main()
