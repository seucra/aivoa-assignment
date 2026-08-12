import io
import pytest
import pypdf
from app.services.document_service import extract_text_from_pdf, DocumentProcessingError


def create_mock_pdf_bytes(text_content: str) -> bytes:
    """Helper to generate valid in-memory PDF bytes with text content."""
    writer = pypdf.PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    # We can write text or embed mock PDF structure
    # For a minimal valid PDF header '%PDF-1.4', let's use PdfWriter output
    output_stream = io.BytesIO()
    writer.write(output_stream)
    return output_stream.getvalue()


def test_pdf_extraction_empty_bytes():
    with pytest.raises(DocumentProcessingError, match="Uploaded file is empty"):
        extract_text_from_pdf(b"", "empty.pdf")


def test_pdf_extraction_invalid_header():
    with pytest.raises(DocumentProcessingError, match="Invalid PDF file header"):
        extract_text_from_pdf(b"This is not a PDF file", "invalid.pdf")
