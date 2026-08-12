import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.db.database import get_db
from app.schemas.complaint import ComplaintCreate, ComplaintResponse, ComplaintBase
from app.schemas.patch import PatchRequest, PatchResponse
from app.schemas.assessment import RiskAssessmentResponse
from app.ai.extraction_graph import run_extraction_workflow
from app.ai.update_graph import run_update_workflow
from app.ai.risk_assessment_graph import run_risk_assessment_workflow
from app.services import complaint_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


class AnalyzeTextRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw complaint text to analyze")


class ComplaintDetailResponse(ComplaintResponse):
    risk_assessment: Optional[RiskAssessmentResponse] = None


@router.post("/analyze", response_model=Dict[str, Any])
def analyze_complaint_text(payload: AnalyzeTextRequest):
    """
    Analyzes conversational or pasted text input using LangGraph extraction.
    Returns structured draft complaint fields and preliminary risk assessment.
    """
    try:
        extracted = run_extraction_workflow(payload.text)
        
        # Run preliminary risk assessment on extracted draft if description exists
        preliminary_risk = None
        if extracted.get("complaint_description") or extracted.get("product_name"):
            preliminary_risk = run_risk_assessment_workflow(extracted)

        return {
            "success": True,
            "extracted_fields": extracted,
            "preliminary_risk_assessment": preliminary_risk
        }
    except Exception as e:
        logger.error(f"Error analyzing complaint text: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze complaint text: {str(e)}"
        )


@router.post("", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(complaint_in: ComplaintCreate, db: Session = Depends(get_db)):
    """Saves a new complaint to the database."""
    try:
        complaint = complaint_service.create_complaint(db, complaint_in)
        return complaint
    except Exception as e:
        logger.error(f"Error creating complaint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create complaint: {str(e)}"
        )


@router.get("", response_model=List[ComplaintResponse])
def list_complaints(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Lists all complaints."""
    return complaint_service.list_complaints(db, skip=skip, limit=limit)


@router.get("/{complaint_id}", response_model=ComplaintDetailResponse)
def get_complaint(complaint_id: str, db: Session = Depends(get_db)):
    """Retrieves a complaint by ID along with its AI Risk Assessment if available."""
    complaint = complaint_service.get_complaint(db, complaint_id)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
        )
    return complaint


@router.post("/{complaint_id}/update", response_model=PatchResponse)
def update_complaint_conversationally(
    complaint_id: str,
    payload: PatchRequest,
    db: Session = Depends(get_db)
):
    """
    Core conversational update endpoint.
    Receives natural language instruction, interprets requested patch via LangGraph,
    validates safety, and deterministically applies changes ONLY to specified fields.
    """
    complaint = complaint_service.get_complaint(db, complaint_id)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
        )

    # Convert current DB model to dict for LLM context
    existing_dict = {
        "customer_name": complaint.customer_name,
        "customer_contact": complaint.customer_contact,
        "product_name": complaint.product_name,
        "product_type": complaint.product_type,
        "batch_number": complaint.batch_number,
        "manufacturing_date": complaint.manufacturing_date,
        "complaint_received_date": complaint.complaint_received_date,
        "quantity": complaint.quantity,
        "affected_quantity": complaint.affected_quantity,
        "complaint_description": complaint.complaint_description,
        "complaint_category": complaint.complaint_category,
        "status": complaint.status,
    }

    workflow_res = run_update_workflow(existing_dict, payload.user_instruction)

    if workflow_res.get("is_ambiguous"):
        return PatchResponse(
            applied_patch={},
            is_ambiguous=True,
            clarification_prompt=workflow_res.get("clarification_prompt"),
            updated_complaint=existing_dict
        )

    patch_dict = workflow_res.get("applied_patch", {})
    if not patch_dict:
        return PatchResponse(
            applied_patch={},
            is_ambiguous=True,
            clarification_prompt="No applicable field changes detected in instruction.",
            updated_complaint=existing_dict
        )

    # Deterministically apply patch in backend service
    updated_complaint_obj, applied_info = complaint_service.apply_patch_to_complaint(
        db, complaint, patch_dict
    )

    updated_dict = {
        "id": updated_complaint_obj.id,
        "customer_name": updated_complaint_obj.customer_name,
        "customer_contact": updated_complaint_obj.customer_contact,
        "product_name": updated_complaint_obj.product_name,
        "product_type": updated_complaint_obj.product_type,
        "batch_number": updated_complaint_obj.batch_number,
        "manufacturing_date": updated_complaint_obj.manufacturing_date,
        "complaint_received_date": updated_complaint_obj.complaint_received_date,
        "quantity": updated_complaint_obj.quantity,
        "affected_quantity": updated_complaint_obj.affected_quantity,
        "complaint_description": updated_complaint_obj.complaint_description,
        "complaint_category": updated_complaint_obj.complaint_category,
        "status": updated_complaint_obj.status,
        "source": updated_complaint_obj.source,
        "created_at": updated_complaint_obj.created_at.isoformat(),
        "updated_at": updated_complaint_obj.updated_at.isoformat(),
    }

    return PatchResponse(
        applied_patch=patch_dict,
        is_ambiguous=False,
        clarification_prompt=None,
        updated_complaint=updated_dict
    )


@router.post("/{complaint_id}/risk-assessment", response_model=RiskAssessmentResponse)
def generate_risk_assessment(complaint_id: str, db: Session = Depends(get_db)):
    """Runs LangGraph risk assessment graph for existing complaint and saves result."""
    complaint = complaint_service.get_complaint(db, complaint_id)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
        )

    complaint_dict = {
        "id": complaint.id,
        "customer_name": complaint.customer_name,
        "product_name": complaint.product_name,
        "product_type": complaint.product_type,
        "batch_number": complaint.batch_number,
        "quantity": complaint.quantity,
        "affected_quantity": complaint.affected_quantity,
        "complaint_description": complaint.complaint_description,
        "complaint_category": complaint.complaint_category
    }

    assessment_data = run_risk_assessment_workflow(complaint_dict)
    if not assessment_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate AI Risk Assessment."
        )

    risk_obj = complaint_service.save_or_update_risk_assessment(db, complaint_id, assessment_data)
    return risk_obj
