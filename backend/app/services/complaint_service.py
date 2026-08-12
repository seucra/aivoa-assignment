import logging
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.db.models import Complaint, RiskAssessment
from app.schemas.complaint import ComplaintCreate

logger = logging.getLogger(__name__)


def create_complaint(db: Session, complaint_in: ComplaintCreate) -> Complaint:
    """Creates and persists a new complaint record in the database."""
    db_obj = Complaint(
        customer_name=complaint_in.customer_name,
        customer_contact=complaint_in.customer_contact,
        product_name=complaint_in.product_name,
        product_type=complaint_in.product_type,
        batch_number=complaint_in.batch_number,
        manufacturing_date=complaint_in.manufacturing_date,
        complaint_received_date=complaint_in.complaint_received_date,
        quantity=complaint_in.quantity,
        affected_quantity=complaint_in.affected_quantity,
        complaint_description=complaint_in.complaint_description,
        complaint_category=complaint_in.complaint_category,
        source=complaint_in.source or "text_input",
        source_filename=complaint_in.source_filename,
        status=complaint_in.status or "LOGGED"
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def get_complaint(db: Session, complaint_id: str) -> Optional[Complaint]:
    """Retrieves a complaint by ID."""
    return db.query(Complaint).filter(Complaint.id == complaint_id).first()


def list_complaints(db: Session, skip: int = 0, limit: int = 100) -> List[Complaint]:
    """Lists complaints ordered by created date descending."""
    return db.query(Complaint).order_by(Complaint.created_at.desc()).offset(skip).limit(limit).all()


def apply_patch_to_complaint(db: Session, complaint: Complaint, patch_dict: Dict[str, Any]) -> Tuple[Complaint, Dict[str, Any]]:
    """
    Deterministically applies a dictionary patch to a complaint instance.
    ONLY fields present in patch_dict with non-None values will be mutated.
    All unrelated fields are strictly untouched!
    """
    applied = {}
    for key, value in patch_dict.items():
        if hasattr(complaint, key) and value is not None:
            old_val = getattr(complaint, key)
            setattr(complaint, key, value)
            applied[key] = {"old": old_val, "new": value}

    complaint.updated_at = datetime.utcnow()
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint, applied


def save_or_update_risk_assessment(db: Session, complaint_id: str, assessment_data: Dict[str, Any]) -> RiskAssessment:
    """Saves or updates the AI risk assessment for a complaint."""
    existing = db.query(RiskAssessment).filter(RiskAssessment.complaint_id == complaint_id).first()
    if existing:
        existing.risk_level = assessment_data.get("risk_level", existing.risk_level)
        existing.confidence = assessment_data.get("confidence", existing.confidence)
        existing.summary = assessment_data.get("summary", existing.summary)
        existing.risk_factors = assessment_data.get("risk_factors", existing.risk_factors)
        existing.missing_information = assessment_data.get("missing_information", existing.missing_information)
        existing.recommended_actions = assessment_data.get("recommended_actions", existing.recommended_actions)
        db_obj = existing
    else:
        db_obj = RiskAssessment(
            complaint_id=complaint_id,
            risk_level=assessment_data.get("risk_level", "MEDIUM"),
            confidence=assessment_data.get("confidence", 0.85),
            summary=assessment_data.get("summary", ""),
            risk_factors=assessment_data.get("risk_factors", []),
            missing_information=assessment_data.get("missing_information", []),
            recommended_actions=assessment_data.get("recommended_actions", [])
        )
        db.add(db_obj)

    db.commit()
    db.refresh(db_obj)
    return db_obj
