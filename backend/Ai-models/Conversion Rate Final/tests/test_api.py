from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
OK = {
    "lead_id": "LEAD-1",
    "client_budget": 50000,
    "industry_type": "Education",
    "meeting_count": 2,
    "sales_stage": "qualified",
    "priority": "high",
    "client_pain_points": "Slow manual workflow",
    "motive_summary": "Looking for an automated CRM",
    "recommended_actions": "Schedule a product demo",
    "reminder_status": "completed",
}


def test_health_and_model_info():
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/model-info").json()["llm_required"] is False


def test_predict_contract_accepts_flat_ten_fields():
    response = client.post("/predict", json=OK)
    body = response.json()
    assert response.status_code == 200
    assert 0 <= body["conversion_score"] <= 100
    assert round(100 - body["conversion_score"], 1) == body["conversion_risk"]
    assert body["recommended_next_action"] == OK["recommended_actions"]


def test_won_stage_has_null_score():
    body = client.post("/predict", json={**OK, "sales_stage": "closed_won"}).json()
    assert body["conversion_score"] is None
    assert body["predicted_outcome"] == "Converted"


def test_lost_stage_has_null_score():
    body = client.post("/predict", json={**OK, "sales_stage": "closed_lost"}).json()
    assert body["conversion_score"] is None
    assert body["predicted_outcome"] == "Not Converted"


def test_missing_and_unknown_fields_rejected():
    assert client.post("/predict", json={"lead_id": "x", "meeting_count": 1}).status_code == 422
    assert client.post("/predict", json={**OK, "unexpected": 1}).status_code == 422
    assert client.post("/predict", json={**OK, "client_budget": -1}).status_code == 422


def test_optional_budget_can_be_null_but_key_is_present():
    assert client.post("/predict", json={**OK, "client_budget": None}).status_code == 200
