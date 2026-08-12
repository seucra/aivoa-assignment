import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.db.models import Complaint, RiskAssessment
from app.main import app
from sqlalchemy.pool import StaticPool

# Create isolated test engine (SQLite in-memory with StaticPool for shared tables)
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Create all database tables on test_engine
Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_analyze_complaint_text_endpoint():
    payload = {
        "text": "Customer: ABC Pharmaceuticals\nProduct: Paracetamol API\nBatch: PCM-2026-081\nQuantity: 5000 kg\nComplaint: Visible particulate matter."
    }
    response = client.post("/api/complaints/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    fields = data["extracted_fields"]
    assert fields["customer_name"] == "ABC Pharmaceuticals"
    assert fields["batch_number"] == "PCM-2026-081"


def test_complaint_crud_and_patch_update_api():
    # 1. Create complaint
    create_payload = {
        "customer_name": "ABC Pharmaceuticals",
        "product_name": "Paracetamol API",
        "batch_number": "PCM-2026-081",
        "quantity": "5000 kg",
        "affected_quantity": "500 kg",
        "complaint_description": "Visible particulate matter observed in received material.",
        "complaint_category": "Particulate / Physical Contamination"
    }
    res = client.post("/api/complaints", json=create_payload)
    assert res.status_code == 201
    complaint_data = res.json()
    complaint_id = complaint_data["id"]

    # 2. Get complaint
    res_get = client.get(f"/api/complaints/{complaint_id}")
    assert res_get.status_code == 200
    assert res_get.json()["quantity"] == "5000 kg"

    # 3. Conversational update API endpoint
    update_payload = {"user_instruction": "Change the quantity to 3000 kg."}
    res_update = client.post(f"/api/complaints/{complaint_id}/update", json=update_payload)
    assert res_update.status_code == 200
    update_data = res_update.json()

    assert update_data["is_ambiguous"] is False
    assert update_data["applied_patch"] == {"quantity": "3000 kg"}
    assert update_data["updated_complaint"]["quantity"] == "3000 kg"

    # Verify unrelated fields in DB remain unchanged
    res_get_updated = client.get(f"/api/complaints/{complaint_id}")
    updated_obj = res_get_updated.json()
    assert updated_obj["quantity"] == "3000 kg"
    assert updated_obj["customer_name"] == "ABC Pharmaceuticals"
    assert updated_obj["batch_number"] == "PCM-2026-081"
    assert updated_obj["complaint_description"] == "Visible particulate matter observed in received material."

    # 4. Generate risk assessment endpoint
    res_risk = client.post(f"/api/complaints/{complaint_id}/risk-assessment")
    assert res_risk.status_code == 200
    risk_data = res_risk.json()
    assert risk_data["risk_level"] in ("LOW", "MEDIUM", "HIGH")
    assert isinstance(risk_data["risk_factors"], list)
