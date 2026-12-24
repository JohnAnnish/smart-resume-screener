import io
import unittest
from unittest.mock import MagicMock, patch
from fastapi import UploadFile
from api.routes import upload_resume


class DemoPersistenceTests(unittest.TestCase):
    @patch("api.routes.is_mocked", return_value=True)
    @patch("api.routes.extract_text_from_pdf", return_value="Synthetic resume")
    @patch("api.routes.extract_candidate_info", return_value={"skills": ["Python"]})
    @patch("api.routes.score_candidate", return_value={"score": 8.5, "justification": "Mock"})
    def test_demo_does_not_write_candidate(self, score, extract, parse, demo):
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = MagicMock(description="Python")
        file = UploadFile(file=io.BytesIO(b"%PDF-synthetic"), filename="demo.pdf")
        result = upload_resume(job_id=1, file=file, db=db)
        self.assertTrue(result["demo_mode"])
        self.assertIsNone(result["candidate_id"])
        db.add.assert_not_called()
        db.commit.assert_not_called()
