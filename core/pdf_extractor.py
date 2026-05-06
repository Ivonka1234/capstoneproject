import pdfplumber
import io


def extract_text_from_path(pdf_path: str) -> str:
    """Extract text from a PDF file path (used by batch scripts)."""
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"[ERROR] Could not read {pdf_path}: {e}")
    return text.strip()


def extract_text_from_bytes(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes (used by Flask API — file uploaded from .NET)."""
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"[ERROR] Could not read PDF bytes: {e}")
    return text.strip()