import unittest
from unittest.mock import patch, Mock
from services import llm_service

class ExtractionFieldsTests(unittest.TestCase):
    @patch.object(llm_service, 'is_mocked', return_value=False)
    @patch.object(llm_service, 'client')
    def test_extra_fields_discarded(self, client, _):
        client.chat.completions.create.return_value = Mock(choices=[Mock(message=Mock(content='{"skills":[],"experience":[],"education":[],"extra":"discard"}'))])
        self.assertEqual(set(llm_service.extract_candidate_info('synthetic')), {'skills','experience','education'})
