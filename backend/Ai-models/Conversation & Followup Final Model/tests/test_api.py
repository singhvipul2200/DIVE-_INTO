"""Offline API contract tests. Gemini calls are mocked; no database is used."""
from datetime import date, timedelta
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from schemas.conversation_analysis import (
    ConversationMode, LLMAnalysisOutput, Priority, RecommendedAction, SalesStage,
)
from services.llm_client import RateLimitError

TODAY = date.today().strftime("%d %b %Y")
FUTURE = (date.today() + timedelta(days=8)).strftime("%d %b %Y")
MOCK_ANALYSIS = LLMAnalysisOutput(
    sales_stage=SalesStage.EVALUATION,
    priority=Priority.MEDIUM,
    recommended_action=RecommendedAction.SEND_DOCUMENTATION,
    conversation_mode=ConversationMode.PROFESSIONAL,
    motive_summary="The client wants a technical specification before deciding.",
    scheduled_followup_date=FUTURE,
    scheduled_followup_time="11:00 AM",
    client_pain_points=["Current system is slow"],
    client_recommendations=["Send a detailed technical specification"],
)
ANALYZE_PAYLOAD = {
    "lead_id": "lead001",
    "bde_id": "emp042",
    "conversation_text": "Client called to discuss integration and requested a detailed technical specification.",
    "previous_conversations": [{
        "lead_id": "LEAD-001", "bde_id": "EMP-042",
        "conversation_text": "First call with client about product requirements.",
        "analysis": {"sales_stage": "INTEREST", "priority": "MEDIUM"},
        "created_at": "2026-10-01T10:00:00+05:30",
    }],
}
ASK_PAYLOAD = {
    "conversation_text": "Client called to discuss integration and requested a detailed technical specification.",
    "question": "Is the client price-sensitive or feature-sensitive?",
}


@pytest.fixture
def client():
    with (
        patch("main.analyze_conversation", return_value=MOCK_ANALYSIS),
        patch("main.ask_question", return_value="The client appears feature-sensitive."),
        patch("main.ask_lead_question", return_value="The client has repeatedly asked for technical details."),
    ):
        from main import app
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client


def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_accepts_history_and_returns_contract(client):
    with patch("main.analyze_conversation", return_value=MOCK_ANALYSIS) as mock_analyze:
        response = client.post("/analyze-conversation", json=ANALYZE_PAYLOAD)
    assert response.status_code == 200, response.text
    data = response.json()
    for field in ("sales_stage", "priority", "recommended_action", "follow_up_days", "reminder", "lead_id", "bde_id", "history_used"):
        assert field in data
    assert data["lead_id"] == "LEAD-001"
    assert data["bde_id"] == "EMP-042"
    assert data["history_used"] == 1
    assert "conversation_id" not in data
    assert mock_analyze.call_args.kwargs["history"][0]["lead_id"] == "LEAD-001"


def test_analyze_works_without_history(client):
    payload = {**ANALYZE_PAYLOAD, "previous_conversations": []}
    response = client.post("/analyze-conversation", json=payload)
    assert response.status_code == 200
    assert response.json()["history_used"] == 0


def test_analyze_rejects_short_text(client):
    response = client.post("/analyze-conversation", json={**ANALYZE_PAYLOAD, "conversation_text": "Too short"})
    assert response.status_code == 422


def test_analyze_rejects_invalid_normalized_id(client):
    response = client.post("/analyze-conversation", json={**ANALYZE_PAYLOAD, "lead_id": "###"})
    assert response.status_code == 422


def test_analyze_rejects_more_than_five_history_records(client):
    history = ANALYZE_PAYLOAD["previous_conversations"] * 6
    response = client.post("/analyze-conversation", json={**ANALYZE_PAYLOAD, "previous_conversations": history})
    assert response.status_code == 422


def test_ask_conversation_ok(client):
    response = client.post("/ask-conversation", json=ASK_PAYLOAD)
    assert response.status_code == 200
    assert response.json()["answer"]


def test_ask_lead_uses_history(client):
    payload = {
        "lead_id": "LEAD-001", "question": "What concerns did the client raise?",
        "previous_conversations": ANALYZE_PAYLOAD["previous_conversations"],
    }
    with patch("main.ask_lead_question", return_value="They requested technical details.") as mock_ask:
        response = client.post("/ask-lead", json=payload)
    assert response.status_code == 200
    assert "technical details" in response.json()["answer"]
    mock_ask.assert_called_once()


def test_ask_lead_without_history_does_not_call_ai(client):
    with patch("main.ask_lead_question") as mock_ask:
        response = client.post("/ask-lead", json={"lead_id": "LEAD-001", "question": "What is the budget?", "previous_conversations": []})
    assert response.status_code == 200
    assert "not enough" in response.json()["answer"].lower()
    mock_ask.assert_not_called()


def test_reminder_today(client):
    response = client.post("/reminder-status", json={"scheduled_followup_date": TODAY, "scheduled_followup_time": "11:00 AM"})
    assert response.status_code == 200
    assert response.json()["status"] == "TODAY"


def test_reminder_not_scheduled(client):
    response = client.post("/reminder-status", json={"scheduled_followup_date": None})
    assert response.status_code == 200
    assert response.json()["status"] == "NOT_SCHEDULED"


def test_notifications_by_date(client):
    payload = {"date": TODAY, "entries": [{"client_name": "Test Client", "client_id": "C1", "scheduled_followup_date": TODAY, "scheduled_followup_time": "11:00 AM"}]}
    response = client.post("/notifications/by-date", json=payload)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["reminder"]["status"] == "TODAY"


def test_notifications_daily(client):
    payload = {"entries": [{"client_name": "Test Client", "scheduled_followup_date": TODAY}]}
    response = client.post("/notifications/daily", json=payload)
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_notifications_client_not_found(client):
    response = client.post("/notifications/client", json={"identifier": "nobody", "entries": [{"client_name": "Test Client"}]})
    assert response.status_code == 404


def test_rate_limit_maps_to_429(client):
    with patch("main.ask_question", side_effect=RateLimitError("quota")):
        response = client.post("/ask-conversation", json=ASK_PAYLOAD)
    assert response.status_code == 429


def test_removed_database_routes_are_not_exposed(client):
    assert client.get("/leads").status_code == 404
    assert client.get("/leads/LEAD-001/history").status_code == 404
