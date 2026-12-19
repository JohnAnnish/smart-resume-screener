import pdfplumber
import io
import logging

logger = logging.getLogger(__name__)
MAX_RESUME_PAGES = 100
MAX_RESUME_TEXT_CHARS = 50_000


class ResumeLimitError(ValueError):
    """The uploaded document exceeds the supported processing limits."""

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts raw text from a PDF file byte stream."""
    parts = []
    total_chars = 0
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if len(pdf.pages) > MAX_RESUME_PAGES:
                raise ResumeLimitError("Resume exceeds the 100-page limit")
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    total_chars += len(extracted) + 1  # Include the newline separator.
                    if total_chars > MAX_RESUME_TEXT_CHARS:
                        raise ResumeLimitError("Extracted resume text exceeds 50,000 characters")
                    parts.append(extracted)
        return "\n".join(parts) + ("\n" if parts else "")
    except ResumeLimitError:
        raise
    except Exception:
        logger.warning("Unable to parse uploaded PDF")
        return ""
