import unittest
from unittest.mock import patch, Mock
from services import llm_service


class LLMServiceTests(unittest.TestCase):
    def response(self, content):
        return Mock(choices=[Mock(message=Mock(content=content))])

    @patch.object(llm_service, "is_mocked", return_value=False)
    @patch.object(llm_service, "client")
    def test_invalid_extraction_raises(self, client, _):
        client.chat.completions.create.return_value = self.response('{"skills": "Python"}')
        with self.assertRaises(llm_service.LLMUnavailableError):
            llm_service.extract_candidate_info("Synthetic resume")

    @patch.object(llm_service, "is_mocked", return_value=False)
    @patch.object(llm_service, "client")
    def test_invalid_scoring_raises(self, client, _):
        client.chat.completions.create.return_value = self.response('{"score": 0, "justification": "invalid"}')
        with self.assertRaises(llm_service.LLMUnavailableError):
            llm_service.score_candidate({}, "Synthetic job")

    @patch.object(llm_service, "is_mocked", return_value=False)
    @patch.object(llm_service, "client")
    def test_valid_extraction(self, client, _):
        client.chat.completions.create.return_value = self.response('{"skills":["Python"],"experience":[],"education":[]}')
        self.assertEqual(llm_service.extract_candidate_info("Python")["skills"], ["Python"])
