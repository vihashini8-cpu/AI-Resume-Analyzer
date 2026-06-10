"""
Resume parsing utilities for extracting text from uploaded files.
"""

from io import BytesIO
from typing import Union

import PyPDF2


class ResumeParseError(Exception):
    """Raised when resume text cannot be extracted."""


def extract_text_from_pdf(
    file_source: Union[str, bytes, BytesIO],
) -> str:
    """
    Extract plain text from a PDF resume.

    Args:
        file_source: File path, raw bytes, or BytesIO buffer of the PDF.

    Returns:
        Extracted text with normalized whitespace.

    Raises:
        ResumeParseError: If the PDF is empty, encrypted, or unreadable.
    """
    try:
        if isinstance(file_source, str):
            with open(file_source, "rb") as pdf_file:
                reader = PyPDF2.PdfReader(pdf_file)
                text = _read_pdf_pages(reader)
        elif isinstance(file_source, bytes):
            text = _read_pdf_pages(PyPDF2.PdfReader(BytesIO(file_source)))
        elif isinstance(file_source, BytesIO):
            file_source.seek(0)
            text = _read_pdf_pages(PyPDF2.PdfReader(file_source))
        else:
            raise ResumeParseError(
                "Unsupported file source type. Expected path, bytes, or BytesIO."
            )
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError(f"Failed to parse PDF: {exc}") from exc

    cleaned = _normalize_text(text)
    if not cleaned.strip():
        raise ResumeParseError(
            "No readable text found in the PDF. "
            "The file may be scanned/image-based or empty."
        )
    return cleaned


def _read_pdf_pages(reader: PyPDF2.PdfReader) -> str:
    """Read all pages from a PDF reader and concatenate text."""
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise ResumeParseError(
                "PDF is password-protected and cannot be read."
            ) from exc

    if len(reader.pages) == 0:
        raise ResumeParseError("PDF contains no pages.")

    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages_text.append(page_text)

    return "\n".join(pages_text)


def _normalize_text(text: str) -> str:
    """Normalize whitespace and line breaks in extracted text."""
    lines = [line.strip() for line in text.splitlines()]
    non_empty_lines = [line for line in lines if line]
    return "\n".join(non_empty_lines)
