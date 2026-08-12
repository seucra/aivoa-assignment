import io
import logging
from typing import Tuple
import pypdf

logger = logging.getLogger(__name__)

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB limit


class DocumentProcessingError(Exception):
    pass


def extract_text_from_pdf(file_bytes: bytes, filename: str) -> str:
    """
    Extracts plain text content from PDF file bytes.
    Validates file size, file header, non-emptiness.
    """
    if not file_bytes:
        raise DocumentProcessingError("Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise DocumentProcessingError(f"File size exceeds limit of 10 MB ({len(file_bytes)} bytes).")

    # Validate PDF magic header '%PDF'
    if not file_bytes.startswith(b"%PDF"):
        raise DocumentProcessingError("Invalid PDF file header. Uploaded file is not a valid PDF.")

    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = pypdf.PdfReader(pdf_file)
        
        extracted_text_parts = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                extracted_text_parts.append(page_text)

        full_text = "\n\n".join(extracted_text_parts).strip()
        if not full_text:
            raise DocumentProcessingError("PDF file contains no readable text content (it may be scanned/image-only).")

        return full_text
    except Exception as e:
        if isinstance(e, DocumentProcessingError):
            raise
        logger.error(f"Error parsing PDF '{filename}': {e}")
        raise DocumentProcessingError(f"Failed to process PDF document: {str(e)}")
