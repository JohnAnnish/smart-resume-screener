import json
import unittest
from unittest.mock import MagicMock, patch
from services import llm_service


class ScoreJustificationBoundsTests(unittest.TestCase):
    @patch("services.llm_service.is_mocked", return_value=False)
    @patch("services.llm_service.client")
    def test_oversized_justification_is_rejected(self, client, mocked):
        client.chat.completions.create.return_value.choices = [
            MagicMock(message=MagicMock(content=json.dumps({"score": 7, "justification": "x" * 4001})))
        ]
        with self.assertRaises(llm_service.LLMUnavailableError):
            llm_service.score_candidate({}, "Python")

    @patch("services.llm_service.is_mocked", return_value=False)
    @patch("services.llm_service.client")
    def test_valid_justification_is_preserved(self, client, mocked):
        client.chat.completions.create.return_value.choices = [
            MagicMock(message=MagicMock(content=json.dumps({"score": 7, "justification": " Relevant experience. "})))
        ]
        self.assertEqual(llm_service.score_candidate({}, "Python")["justification"], "Relevant experience.")
