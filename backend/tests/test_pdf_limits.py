import unittest
from unittest.mock import Mock, patch
from utils.pdf_parser import extract_text_from_pdf, ResumeLimitError


class PdfLimitTests(unittest.TestCase):
    @patch("utils.pdf_parser.pdfplumber.open")
    def test_page_limit_prevents_extraction(self, open_pdf):
        page = Mock()
        open_pdf.return_value.__enter__.return_value.pages = [page] * 101
        with self.assertRaises(ResumeLimitError):
            extract_text_from_pdf(b"synthetic")
        page.extract_text.assert_not_called()

    @patch("utils.pdf_parser.pdfplumber.open")
    def test_text_limit_stops_processing(self, open_pdf):
        first = Mock()
        first.extract_text.return_value = "x" * 50000
        next_page = Mock()
        open_pdf.return_value.__enter__.return_value.pages = [first, next_page]
        with self.assertRaises(ResumeLimitError):
            extract_text_from_pdf(b"synthetic")
        next_page.extract_text.assert_not_called()

    @patch("utils.pdf_parser.pdfplumber.open")
    def test_exact_limit_is_accepted(self, open_pdf):
        page = Mock()
        page.extract_text.return_value = "x" * 49999
        open_pdf.return_value.__enter__.return_value.pages = [page]
        self.assertEqual(len(extract_text_from_pdf(b"synthetic")), 50000)

    @patch("utils.pdf_parser.pdfplumber.open")
    def test_malformed_file_still_returns_empty_text(self, open_pdf):
        open_pdf.side_effect = ValueError("bad pdf")
        self.assertEqual(extract_text_from_pdf(b"synthetic"), "")
