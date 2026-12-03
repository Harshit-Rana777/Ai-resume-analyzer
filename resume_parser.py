"""Modules 1 and 2: validate the upload and extract raw text from PDF / DOCX."""
import io

from docx import Document
from pypdf import PdfReader

MAX_FILE_SIZE_MB = 5
ALLOWED_EXTENSIONS = (".pdf", ".docx")


class ResumeError(ValueError):
    """Raised for invalid or unreadable resumes (message is safe to show the user)."""


def validate_file(filename: str, size_bytes: int) -> None:
    if not filename.lower().endswith(ALLOWED_EXTENSIONS):
        raise ResumeError("Unsupported file type. Please upload a PDF or DOCX resume.")
    if size_bytes == 0:
        raise ResumeError("The file is empty.")
    if size_bytes > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise ResumeError(f"File is too large. Maximum size is {MAX_FILE_SIZE_MB} MB.")


def extract_text_from_pdf(data: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [(page.extract_text() or "") for page in reader.pages]  # every page
    except Exception as exc:  # corrupted / encrypted file
        raise ResumeError("Could not read this PDF. It may be corrupted or password protected.") from exc
    return "\n".join(pages)


def extract_text_from_docx(data: bytes) -> str:
    try:
        doc = Document(io.BytesIO(data))
    except Exception as exc:
        raise ResumeError("Could not read this DOCX file.") from exc
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:  # many resumes keep skills inside tables
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


def extract_text(filename: str, data: bytes) -> str:
    """Validate then extract. Works on in-memory bytes: nothing is written to disk."""
    validate_file(filename, len(data))
    if filename.lower().endswith(".pdf"):
        text = extract_text_from_pdf(data)
    else:
        text = extract_text_from_docx(data)
    if len(text.strip()) < 30:
        raise ResumeError(
            "Very little text was found. Scanned/image-only resumes are not supported "
            "(OCR is an optional extension)."
        )
    return text
