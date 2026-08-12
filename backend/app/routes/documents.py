import logging
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.services.document_service import extract_text_from_pdf, DocumentProcessingError
from app.ai.extraction_graph import run_extraction_workflow
from app.ai.risk_assessment_graph import run_risk_assessment_workflow

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/analyze", response_model=Dict[str, Any])
async def analyze_document_pdf(file: UploadFile = File(...)):
    """
    Accepts PDF file upload, parses plain text content,
    and runs LangGraph complaint extraction workflow.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only PDF files (.pdf) are supported."
        )

    try:
        content_bytes = await file.read()
        extracted_text = extract_text_from_pdf(content_bytes, file.filename)

        # Run extraction workflow on document text
        extracted_fields = run_extraction_workflow(extracted_text)

        # Set document metadata source
        extracted_fields["source"] = "pdf_upload"
        extracted_fields["source_filename"] = file.filename

        # Run preliminary risk assessment
        preliminary_risk = None
        if extracted_fields.get("complaint_description") or extracted_fields.get("product_name"):
            preliminary_risk = run_risk_assessment_workflow(extracted_fields)

        return {
            "success": True,
            "filename": file.filename,
            "extracted_text_preview": extracted_text[:300] + ("..." if len(extracted_text) > 300 else ""),
            "extracted_fields": extracted_fields,
            "preliminary_risk_assessment": preliminary_risk
        }

    except DocumentProcessingError as dpe:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(dpe)
        )
    except Exception as e:
        logger.error(f"Error processing PDF upload '{file.filename}': {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred while parsing document: {str(e)}"
        )
