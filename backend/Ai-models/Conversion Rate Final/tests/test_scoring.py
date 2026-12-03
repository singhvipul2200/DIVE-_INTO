from app.scoring import score_lead

BASE = {
    "lead_id": "L1", "client_budget": None, "industry_type": "Education",
    "meeting_count": 0, "sales_stage": "new", "priority": "medium",
    "client_pain_points": "", "motive_summary": "",
    "recommended_actions": "", "reminder_status": "",
}


def test_unknown_lead_is_neutral():
    result = score_lead(BASE)
    assert result["conversion_score"] == 50.0
    assert result["predicted_outcome"] == "Unlikely to Convert"


def test_high_potential_lead():
    result = score_lead({**BASE, "meeting_count": 3, "client_budget": 50000,
        "sales_stage": "qualified", "priority": "high", "reminder_status": "completed",
        "client_pain_points": "slow manual workflow"})
    assert result["conversion_score"] == 87.0
    assert result["risk_category"] == "Low"
    assert result["conversion_risk"] == 13.0


def test_recommended_actions_are_returned():
    result = score_lead({**BASE, "recommended_actions": "Call the client tomorrow"})
    assert result["recommended_next_action"] == "Call the client tomorrow"


def test_overdue_followup_reduces_score():
    result = score_lead({**BASE, "reminder_status": "overdue"})
    assert result["conversion_score"] == 42.0
    assert "overdue" in result["key_conversion_factors"][4]["explanation"].lower()


def test_won_and_lost_stages_are_terminal():
    won = score_lead({**BASE, "sales_stage": "closed_won"})
    lost = score_lead({**BASE, "sales_stage": "closed_lost"})
    assert won["conversion_score"] is None and won["predicted_outcome"] == "Converted"
    assert lost["conversion_score"] is None and lost["predicted_outcome"] == "Not Converted"


def test_disqualified_lead_is_scored_low():
    result = score_lead({**BASE, "sales_stage": "disqualified", "client_budget": 0,
                         "priority": "low", "reminder_status": "overdue"})
    assert result["conversion_score"] == 1.0


def test_industry_is_context_not_arbitrary_points():
    a = score_lead(BASE)
    b = score_lead({**BASE, "industry_type": "Healthcare"})
    assert a["conversion_score"] == b["conversion_score"]
