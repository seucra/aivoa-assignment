import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.db.models import Complaint
from app.services.complaint_service import create_complaint, apply_patch_to_complaint
from app.schemas.complaint import ComplaintCreate
from app.ai.update_graph import run_update_workflow


@pytest.fixture
def db_session():
    """Provides a fresh SQLite in-memory database session for deterministic testing."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_partial_update_single_field_safety(db_session):
    """
    CRITICAL MANDATORY TEST:
    Create a complaint with 10 populated fields.
    Apply update: 'Change quantity to 3000 kg'.
    Assert: ONLY quantity changed. Every unrelated field remains 100% unchanged!
    """
    complaint_in = ComplaintCreate(
        customer_name="ABC Pharmaceuticals",
        customer_contact="qa@abcpharma.com",
        product_name="Paracetamol API",
        product_type="API",
        batch_number="PCM-2026-081",
        manufacturing_date="2025-11-15",
        complaint_received_date="2026-08-10",
        quantity="5000 kg",
        affected_quantity="500 kg",
        complaint_description="Visible particulate matter observed in received material.",
        complaint_category="Particulate / Physical Contamination"
    )
    
    complaint = create_complaint(db_session, complaint_in)
    
    # Capture initial values of all 10 fields
    initial_customer = complaint.customer_name
    initial_contact = complaint.customer_contact
    initial_product = complaint.product_name
    initial_product_type = complaint.product_type
    initial_batch = complaint.batch_number
    initial_mfg_date = complaint.manufacturing_date
    initial_received_date = complaint.complaint_received_date
    initial_quantity = complaint.quantity
    initial_affected_quantity = complaint.affected_quantity
    initial_description = complaint.complaint_description
    initial_category = complaint.complaint_category

    # Run update workflow with instruction "Change the quantity to 3000 kg."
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
    }

    instruction = "Change the quantity to 3000 kg."
    workflow_result = run_update_workflow(existing_dict, instruction)

    patch_dict = workflow_result["applied_patch"]
    assert patch_dict == {"quantity": "3000 kg"}, f"Expected ONLY quantity in patch, got: {patch_dict}"

    # Apply patch to database object
    updated_complaint, applied = apply_patch_to_complaint(db_session, complaint, patch_dict)

    # ASSERTIONS:
    # 1. quantity MUST change to "3000 kg"
    assert updated_complaint.quantity == "3000 kg"

    # 2. ALL 10 unrelated fields MUST be strictly unchanged!
    assert updated_complaint.customer_name == initial_customer
    assert updated_complaint.customer_contact == initial_contact
    assert updated_complaint.product_name == initial_product
    assert updated_complaint.product_type == initial_product_type
    assert updated_complaint.batch_number == initial_batch
    assert updated_complaint.manufacturing_date == initial_mfg_date
    assert updated_complaint.complaint_received_date == initial_received_date
    assert updated_complaint.affected_quantity == initial_affected_quantity
    assert updated_complaint.complaint_description == initial_description
    assert updated_complaint.complaint_category == initial_category


def test_partial_update_multi_field_safety(db_session):
    """
    TEST: Multi-field update.
    Instruction: 'Change customer to Zenith Pharma and batch to ZP-2026-01'
    Assert ONLY customer_name and batch_number change.
    """
    complaint_in = ComplaintCreate(
        customer_name="ABC Pharmaceuticals",
        product_name="Paracetamol API",
        batch_number="PCM-2026-081",
        quantity="5000 kg",
        complaint_description="Visible particulate matter observed in received material."
    )
    complaint = create_complaint(db_session, complaint_in)

    existing_dict = {
        "customer_name": complaint.customer_name,
        "product_name": complaint.product_name,
        "batch_number": complaint.batch_number,
        "quantity": complaint.quantity,
        "complaint_description": complaint.complaint_description
    }

    instruction = "Change customer to Zenith Pharma and batch number to ZP-2026-01."
    workflow_result = run_update_workflow(existing_dict, instruction)

    patch_dict = workflow_result["applied_patch"]
    
    # Assert patch contains ONLY specified fields
    assert "customer_name" in patch_dict
    assert patch_dict["customer_name"] == "Zenith Pharma"
    assert "batch_number" in patch_dict
    assert patch_dict["batch_number"] == "ZP-2026-01"
    assert "quantity" not in patch_dict
    assert "product_name" not in patch_dict
    assert "complaint_description" not in patch_dict

    updated_complaint, _ = apply_patch_to_complaint(db_session, complaint, patch_dict)

    assert updated_complaint.customer_name == "Zenith Pharma"
    assert updated_complaint.batch_number == "ZP-2026-01"
    assert updated_complaint.quantity == "5000 kg"
    assert updated_complaint.product_name == "Paracetamol API"


def test_ambiguous_update_safety(db_session):
    """
    TEST: Ambiguous user request 'Change the complaint'.
    Assert system flags ambiguity, requests clarification, and mutates 0 fields.
    """
    complaint_in = ComplaintCreate(
        customer_name="ABC Pharmaceuticals",
        quantity="5000 kg"
    )
    complaint = create_complaint(db_session, complaint_in)
    existing_dict = {"customer_name": complaint.customer_name, "quantity": complaint.quantity}

    instruction = "Change the complaint."
    workflow_result = run_update_workflow(existing_dict, instruction)

    assert workflow_result["is_ambiguous"] is True
    assert workflow_result["clarification_prompt"] is not None
    assert len(workflow_result["applied_patch"]) == 0

    # Ensure 0 changes applied
    assert complaint.customer_name == "ABC Pharmaceuticals"
    assert complaint.quantity == "5000 kg"
