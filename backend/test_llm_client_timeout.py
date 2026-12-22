import importlib
import unittest
from unittest.mock import patch
from services import llm_service


class ProviderTimeoutTests(unittest.TestCase):
    def test_client_uses_bounded_request_settings(self):
        try:
            with patch("openai.OpenAI") as factory:
                importlib.reload(llm_service)
                self.assertEqual(factory.call_args.kwargs["timeout"], 30.0)
                self.assertEqual(factory.call_args.kwargs["max_retries"], 2)
        finally:
            importlib.reload(llm_service)
