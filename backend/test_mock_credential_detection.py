import os
import unittest
from unittest.mock import patch

from services.llm_service import is_mocked


class MockCredentialDetectionTests(unittest.TestCase):
    def test_missing_or_whitespace_key_uses_demo_mode(self):
        for value in (None, "", "   ", "\\t"):
            with self.subTest(value=value):
                env = {} if value is None else {"OPENAI_API_KEY": value}
                with patch.dict(os.environ, env, clear=True):
                    self.assertTrue(is_mocked())

    def test_placeholder_matching_ignores_case_and_outer_whitespace(self):
        for value in ("mock-key", " MOCK-KEY ", "Your_OpenAI_API_Key_Here"):
            with self.subTest(value=value), patch.dict(os.environ, {"OPENAI_API_KEY": value}):
                self.assertTrue(is_mocked())

    def test_real_key_is_not_treated_as_demo(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test-placeholder"}):
            self.assertFalse(is_mocked())


if __name__ == "__main__":
    unittest.main()
