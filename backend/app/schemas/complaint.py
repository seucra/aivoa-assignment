from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ComplaintBase(BaseModel):
    customer_name: Optional[str] = Field(None, description="Name of the pharmaceutical customer or company")
    customer_contact: Optional[str] = Field(None, description="Contact person, email, or phone of the customer")
    product_name: Optional[str] = Field(None, description="Name of the pharmaceutical product or active ingredient")
    product_type: Optional[str] = Field(None, description="Type of product e.g. API, Finished Dosage Form (FDF), Excipient, Packaging")
    batch_number: Optional[str] = Field(None, description="Exact batch or lot number, preserved verbatim")
    manufacturing_date: Optional[str] = Field(None, description="Manufacturing date of the batch if specified")
    complaint_received_date: Optional[str] = Field(None, description="Date complaint was received or reported")
    quantity: Optional[str] = Field(None, description="Total quantity of material received or delivered (e.g. 5000 kg)")
    affected_quantity: Optional[str] = Field(None, description="Quantity affected by the reported issue (e.g. 500 kg)")
    complaint_description: Optional[str] = Field(None, description="Factual description of the defect, observation, or issue")
    complaint_category: Optional[str] = Field(None, description="Category of defect e.g. Particulate / Physical Contamination, Packaging, Labeling, Chemical Specification, Physical Damage")


class ComplaintCreate(ComplaintBase):
    source: Optional[str] = "text_input"
    source_filename: Optional[str] = None
    status: Optional[str] = "LOGGED"


class ComplaintExtractionSchema(ComplaintBase):
    """Schema for extracting complaint fields from raw text/document"""
    pass


class ComplaintResponse(ComplaintBase):
    id: str
    source: str
    source_filename: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
