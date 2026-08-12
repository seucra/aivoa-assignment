import pytest
from app.ai.extraction_graph import run_extraction_workflow


def test_extraction_full_complaint_text():
    """Test extracting structured fields from a full complaint text."""
    sample_text = (
        "Customer: ABC Pharmaceuticals\n"
        "Product: Paracetamol API\n"
        "Batch: PCM-2026-081\n"
        "Quantity: 5000 kg\n"
        "Affected Quantity: 500 kg\n"
        "Complaint: Visible particulate matter observed in received material."
    )
    result = run_extraction_workflow(sample_text)

    assert result.get("customer_name") == "ABC Pharmaceuticals"
    assert result.get("product_name") == "Paracetamol API"
    assert result.get("batch_number") == "PCM-2026-081"
    assert result.get("quantity") == "5000 kg"
    assert result.get("affected_quantity") == "500 kg"
    assert "particulate" in result.get("complaint_description", "").lower()


def test_extraction_incomplete_text_handles_nulls():
    """Test extracting fields when some fields are missing (returns nulls, doesn't invent)."""
    sample_text = "Received Paracetamol API with black specks. Batch PCM-2026-081."
    result = run_extraction_workflow(sample_text)

    assert result.get("product_name") == "Paracetamol API"
    assert result.get("batch_number") == "PCM-2026-081"
    # Customer name was not specified in text, should be missing/None
    assert result.get("customer_name") is None
