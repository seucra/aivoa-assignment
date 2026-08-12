from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime


class RiskAssessmentSchema(BaseModel):
    risk_level: str = Field(..., description="Overall risk classification: LOW, MEDIUM, or HIGH")
    confidence: float = Field(..., description="Confidence score between 0.0 and 1.0")
    summary: str = Field(..., description="Concise executive summary of the potential risk")
    risk_factors: List[str] = Field(default_factory=list, description="Key risk factors identified")
    missing_information: List[str] = Field(default_factory=list, description="Critical fields or information currently missing")
    recommended_actions: List[str] = Field(default_factory=list, description="Recommended next actions for Quality Assurance team")


class RiskAssessmentResponse(RiskAssessmentSchema):
    id: str
    complaint_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
