import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base


def generate_uuid():
    return str(uuid.uuid4())


def generate_complaint_id():
    return f"CMP-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(String, primary_key=True, default=generate_complaint_id)
    customer_name = Column(String, nullable=True)
    customer_contact = Column(String, nullable=True)
    product_name = Column(String, nullable=True)
    product_type = Column(String, nullable=True)  # e.g., "API", "Finished Dosage Form (FDF)"
    batch_number = Column(String, nullable=True)
    manufacturing_date = Column(String, nullable=True)
    complaint_received_date = Column(String, nullable=True)
    quantity = Column(String, nullable=True)
    affected_quantity = Column(String, nullable=True)
    complaint_description = Column(Text, nullable=True)
    complaint_category = Column(String, nullable=True)
    source = Column(String, default="text_input")  # text_input, pdf_upload, conversational
    source_filename = Column(String, nullable=True)
    status = Column(String, default="LOGGED")  # LOGGED, UNDER_REVIEW, RESOLVED, CLOSED
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Conceptual separation: Risk assessment stored in dedicated table
    risk_assessment = relationship("RiskAssessment", back_populates="complaint", uselist=False, cascade="all, delete-orphan")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(String, primary_key=True, default=generate_uuid)
    complaint_id = Column(String, ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, unique=True)
    risk_level = Column(String, nullable=False)  # LOW, MEDIUM, HIGH
    confidence = Column(Float, default=0.85)
    summary = Column(Text, nullable=True)
    risk_factors = Column(JSON, default=list)
    missing_information = Column(JSON, default=list)
    recommended_actions = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    complaint = relationship("Complaint", back_populates="risk_assessment")
