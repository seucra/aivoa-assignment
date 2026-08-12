from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class ComplaintPatchSchema(BaseModel):
    """
    Schema for partial conversational updates.
    IMPORTANT: Every field is Optional and MUST default to None.
    Only fields explicitly requested by the user to be changed should be set to non-None values.
    """
    customer_name: Optional[str] = Field(default=None, description="Updated customer name IF explicitly requested by user, else None")
    customer_contact: Optional[str] = Field(default=None, description="Updated customer contact IF explicitly requested by user, else None")
    product_name: Optional[str] = Field(default=None, description="Updated product name IF explicitly requested by user, else None")
    product_type: Optional[str] = Field(default=None, description="Updated product type IF explicitly requested by user, else None")
    batch_number: Optional[str] = Field(default=None, description="Updated batch number IF explicitly requested by user, else None")
    manufacturing_date: Optional[str] = Field(default=None, description="Updated manufacturing date IF explicitly requested by user, else None")
    complaint_received_date: Optional[str] = Field(default=None, description="Updated complaint received date IF explicitly requested by user, else None")
    quantity: Optional[str] = Field(default=None, description="Updated total quantity IF explicitly requested by user, else None")
    affected_quantity: Optional[str] = Field(default=None, description="Updated affected quantity IF explicitly requested by user, else None")
    complaint_description: Optional[str] = Field(default=None, description="Updated complaint description IF explicitly requested by user, else None")
    complaint_category: Optional[str] = Field(default=None, description="Updated complaint category IF explicitly requested by user, else None")
    status: Optional[str] = Field(default=None, description="Updated status IF explicitly requested by user, else None")


class PatchRequest(BaseModel):
    user_instruction: str = Field(..., description="User's natural language update instruction (e.g., 'Change quantity to 3000 kg')")


class PatchResponse(BaseModel):
    applied_patch: Dict[str, Any] = Field(default_factory=dict, description="Fields that were actually updated")
    is_ambiguous: bool = Field(default=False, description="True if instruction was too vague to interpret safely")
    clarification_prompt: Optional[str] = Field(default=None, description="Explanation/prompt if request was ambiguous")
    updated_complaint: Optional[Dict[str, Any]] = Field(default=None, description="Complete complaint state after update")
