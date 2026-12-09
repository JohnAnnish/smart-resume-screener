import pdfplumber
import io
import logging

logger = logging.getLogger(__name__)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts raw text from a PDF file byte stream."""
    parts = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    parts.append(extracted)
        return "\n".join(parts) + ("\n" if parts else "")
    except Exception:
        logger.warning("Unable to parse uploaded PDF")
        return ""
