# """Deterministic, explainable lead-conversion scoring using the ten-field flat input."""

# MODEL_VERSION = "2.1.0"
# MODEL_TYPE = "transparent_rule_based"
# NOTE = ("Heuristic score, not a calibrated probability. Validate against historical "
#         "won/lost leads before business-critical use.")
# BASE, MIN_SCORE, MAX_SCORE = 50.0, 1.0, 99.0
# LIKELY_CUTOFF = 60.0
# CUTS = [(75, "Low"), (55, "Moderate"), (35, "High")]
# WON_STAGES = {"closed_won", "closed won", "won"}
# LOST_STAGES = {"closed_lost", "closed lost", "lost"}


# def _n(value):
#     return str(value or "").strip().lower()


# def _has(text, words):
#     value = _n(text)
#     return any(word in value for word in words)


# def _terminal(lead_id, status):
#     won = status == "WON"
#     return {
#         "lead_id": lead_id,
#         "conversion_score": None,
#         "conversion_risk": None,
#         "risk_category": "Not Applicable",
#         "predicted_outcome": "Converted" if won else "Not Converted",
#         "crm_conversion_status": status,
#         "status_source": "sales_stage",
#         "key_conversion_factors": [{
#             "factor": "Sales stage", "influence": "neutral", "points": 0,
#             "explanation": f"Sales stage indicates the deal is already {'won' if won else 'lost'}; no prediction is needed."
#         }],
#         "recommended_next_action": "Review the existing CRM deal record." if won else
#                                    "Review the loss reason and decide whether re-engagement is appropriate.",
#     }


# def _action(score, overdue, supplied_action):
#     if supplied_action and supplied_action.strip():
#         return supplied_action.strip()
#     if score >= 75:
#         action = "Prioritise the lead: confirm the decision-maker, agree a clear next step and send a tailored proposal."
#     elif score >= 55:
#         action = "Follow up promptly, confirm requirements and budget fit, and agree a dated next step."
#     elif score >= 35:
#         action = "Contact the lead to find the main blocker, clarify value and budget, and schedule a focused follow-up."
#     else:
#         action = "Re-qualify before investing more effort: verify need, authority, budget, timing and willingness to engage."
#     if overdue:
#         action += " Review the overdue follow-up and reach out promptly."
#     return action


# def score_lead(p):
#     """Score a lead from the ten supported request fields; no transcript or nested objects required."""
#     lead_id = p["lead_id"]
#     stage_text = p["sales_stage"]
#     stage = _n(stage_text)

#     if stage in WON_STAGES:
#         return _terminal(lead_id, "WON")
#     if stage in LOST_STAGES:
#         return _terminal(lead_id, "LOST")

#     score, factors = BASE, []

#     def add(name, points, explanation):
#         nonlocal score
#         score += points
#         factors.append({
#             "factor": name,
#             "points": points,
#             "explanation": explanation,
#             "influence": "positive" if points > 0 else "negative" if points < 0 else "neutral",
#         })

#     meetings = p["meeting_count"]
#     if meetings == 0:
#         add("Meetings", 0, "No meetings recorded; this is not penalised by itself.")
#     elif meetings == 1:
#         add("Meetings", 3, "One meeting indicates initial engagement.")
#     elif meetings <= 3:
#         add("Meetings", 8, f"{meetings} meetings indicate continued engagement.")
#     else:
#         add("Meetings", 10, f"{meetings} meetings indicate sustained engagement; confirm real progress.")

#     budget = p["client_budget"]
#     if budget is None:
#         add("Budget", 0, "Budget unknown; not treated as negative.")
#     elif budget <= 0:
#         add("Budget", -7, "Zero budget: budget is not yet established.")
#     else:
#         add("Budget", 4, "Budget provided; affordability still needs checking.")

#     if "disqualified" in stage:
#         add("Sales stage", -30, f"Stage '{stage_text}' indicates a disqualified lead.")
#     elif _has(stage, ["negotiation", "proposal", "contract", "decision"]):
#         add("Sales stage", 14, f"Stage '{stage_text}' suggests the lead is progressing.")
#     elif _has(stage, ["qualified", "discovery", "meeting", "evaluation"]):
#         add("Sales stage", 8, f"Stage '{stage_text}' suggests active evaluation.")
#     else:
#         add("Sales stage", 0, f"Stage '{stage_text}' has no mapped scoring rule.")

#     priority = _n(p["priority"])
#     if _has(priority, ["urgent", "high", "hot"]):
#         add("Priority", 6, f"Priority '{p['priority']}' deserves timely attention.")
#     elif _has(priority, ["low", "cold"]):
#         add("Priority", -5, f"Priority '{p['priority']}' suggests lower urgency.")
#     else:
#         add("Priority", 0, f"Priority '{p['priority']}' has no positive or negative scoring rule.")

#     reminder = _n(p["reminder_status"])
#     overdue = _has(reminder, ["overdue", "over_due", "missed", "no response", "unanswered"])
#     if overdue:
#         add("Follow-up", -8, "The reminder or scheduled follow-up is overdue or missed.")
#     elif _has(reminder, ["completed", "done", "today", "scheduled", "responded", "pending"]):
#         add("Follow-up", 6, "A follow-up is pending, scheduled, completed or answered.")
#     else:
#         add("Follow-up", 0, "No recognised follow-up status was provided.")

#     need = " ".join(filter(None, [p.get("client_pain_points", ""), p.get("motive_summary", "")]))
#     if _has(need, ["clear need", "urgent", "business problem", "pain point", "needs", "need to", "looking for", "slow", "difficulty", "problem", "manual", "automated"]):
#         add("Need / motive", 5, "The pain points or motive indicate an identifiable business need.")
#     else:
#         add("Need / motive", 0, "No recognised need indicator was found in the supplied notes.")

#     # Industry is retained as model context, but is not assigned arbitrary points.
#     add("Industry", 0, f"Industry '{p['industry_type']}' is recorded as context and does not independently change the score.")

#     score = round(max(MIN_SCORE, min(MAX_SCORE, score)), 1)
#     category = next((name for cutoff, name in CUTS if score >= cutoff), "Very High")
   
#     return {
#     "conversion_probability": f"{score:.0f}%",
#     "conversion_risk": f"{100 - score:.0f}%",

#     "predicted_outcome": (
#         "Likely to Convert"
#         if score >= LIKELY_CUTOFF
#         else "Unlikely to Convert"
#     ),

#     "risk_category": category
# }

"""Deterministic, explainable lead-conversion scoring."""

MODEL_VERSION = "2.1.0"
MODEL_TYPE = "transparent_rule_based"

NOTE = (
    "Heuristic score, not a calibrated probability. Validate against "
    "historical won/lost leads before business-critical use."
)

BASE, MIN_SCORE, MAX_SCORE = 50.0, 1.0, 99.0
LIKELY_CUTOFF = 60.0

CUTS = [
    (75, "Low"),
    (55, "Moderate"),
    (35, "High"),
]

WON_STAGES = {"closed_won", "closed won", "won"}
LOST_STAGES = {"closed_lost", "closed lost", "lost"}


def _n(value):
    return str(value or "").strip().lower()


def _has(text, words):
    value = _n(text)
    return any(word in value for word in words)


def _terminal(lead_id, status):
    won = status == "WON"

    return {
        "lead_id": lead_id,
        "conversion_probability": None,
        "conversion_risk": None,
        "conversion_score": None,
        "risk_category": "Not Applicable",
        "predicted_outcome": (
            "Converted" if won else "Not Converted"
        ),
        "crm_conversion_status": status,
        "status_source": "sales_stage",
        "key_conversion_factors": [
            {
                "factor": "Sales stage",
                "influence": "neutral",
                "points": 0,
                "explanation": (
                    f"Sales stage indicates the deal is already "
                    f"{'won' if won else 'lost'}; no prediction is needed."
                ),
            }
        ],
        "recommended_next_action": (
            "Review the existing CRM deal record."
            if won
            else "Review the loss reason and decide whether "
                 "re-engagement is appropriate."
        ),
    }


def _action(score, overdue, supplied_action):
    if supplied_action and supplied_action.strip():
        return supplied_action.strip()

    if score >= 75:
        action = (
            "Prioritise the lead: confirm the decision-maker, "
            "agree a clear next step and send a tailored proposal."
        )
    elif score >= 55:
        action = (
            "Follow up promptly, confirm requirements and budget fit, "
            "and agree a dated next step."
        )
    elif score >= 35:
        action = (
            "Contact the lead to find the main blocker, clarify value "
            "and budget, and schedule a focused follow-up."
        )
    else:
        action = (
            "Re-qualify before investing more effort: verify need, "
            "authority, budget, timing and willingness to engage."
        )

    if overdue:
        action += " Review the overdue follow-up and reach out promptly."

    return action


def score_lead(p):
    """Score a lead using the ten supported request fields."""

    lead_id = p["lead_id"]
    stage_text = p["sales_stage"]
    stage = _n(stage_text)

    # Already converted or lost leads do not need prediction.
    if stage in WON_STAGES:
        return _terminal(lead_id, "WON")

    if stage in LOST_STAGES:
        return _terminal(lead_id, "LOST")

    score = BASE
    factors = []

    def add(name, points, explanation):
        nonlocal score
        score += points

        factors.append({
            "factor": name,
            "points": points,
            "explanation": explanation,
            "influence": (
                "positive" if points > 0
                else "negative" if points < 0
                else "neutral"
            ),
        })

    # Meeting count
    meetings = p["meeting_count"]

    if meetings == 0:
        add(
            "Meetings", 0,
            "No meetings recorded; this is not penalised by itself."
        )
    elif meetings == 1:
        add(
            "Meetings", 3,
            "One meeting indicates initial engagement."
        )
    elif meetings <= 3:
        add(
            "Meetings", 8,
            f"{meetings} meetings indicate continued engagement."
        )
    else:
        add(
            "Meetings", 10,
            f"{meetings} meetings indicate sustained engagement; "
            "confirm real progress."
        )

    # Client budget
    budget = p["client_budget"]

    if budget is None:
        add(
            "Budget", 0,
            "Budget unknown; not treated as negative."
        )
    elif budget <= 0:
        add(
            "Budget", -7,
            "Zero budget: budget is not yet established."
        )
    else:
        add(
            "Budget", 4,
            "Budget provided; affordability still needs checking."
        )

    # Sales stage
    if "disqualified" in stage:
        add(
            "Sales stage", -30,
            f"Stage '{stage_text}' indicates a disqualified lead."
        )
    elif _has(stage, ["negotiation", "proposal", "contract", "decision"]):
        add(
            "Sales stage", 14,
            f"Stage '{stage_text}' suggests the lead is progressing."
        )
    elif _has(stage, ["qualified", "discovery", "meeting", "evaluation"]):
        add(
            "Sales stage", 8,
            f"Stage '{stage_text}' suggests active evaluation."
        )
    else:
        add(
            "Sales stage", 0,
            f"Stage '{stage_text}' has no mapped scoring rule."
        )

    # Priority
    priority = _n(p["priority"])

    if _has(priority, ["urgent", "high", "hot"]):
        add(
            "Priority", 6,
            f"Priority '{p['priority']}' deserves timely attention."
        )
    elif _has(priority, ["low", "cold"]):
        add(
            "Priority", -5,
            f"Priority '{p['priority']}' suggests lower urgency."
        )
    else:
        add(
            "Priority", 0,
            f"Priority '{p['priority']}' has no positive or negative scoring rule."
        )

    # Follow-up status
    reminder = _n(p["reminder_status"])

    overdue = _has(
        reminder,
        ["overdue", "over_due", "missed", "no response", "unanswered"]
    )

    if overdue:
        add(
            "Follow-up", -8,
            "The reminder or scheduled follow-up is overdue or missed."
        )
    elif _has(
        reminder,
        ["completed", "done", "today", "scheduled", "responded", "pending"]
    ):
        add(
            "Follow-up", 6,
            "A follow-up is pending, scheduled, completed or answered."
        )
    else:
        add(
            "Follow-up", 0,
            "No recognised follow-up status was provided."
        )

    # Client need and motive
    need = " ".join(
        filter(
            None,
            [
                p.get("client_pain_points", ""),
                p.get("motive_summary", ""),
            ],
        )
    )

    if _has(
        need,
        [
            "clear need", "urgent", "business problem", "pain point",
            "needs", "need to", "looking for", "slow", "difficulty",
            "problem", "manual", "automated",
        ],
    ):
        add(
            "Need / motive", 5,
            "The pain points or motive indicate an identifiable business need."
        )
    else:
        add(
            "Need / motive", 0,
            "No recognised need indicator was found in the supplied notes."
        )

    # Industry is context only; no arbitrary points.
    add(
        "Industry", 0,
        f"Industry '{p['industry_type']}' is recorded as context "
        "and does not independently change the score."
    )

    # Final score
    score = round(
        max(MIN_SCORE, min(MAX_SCORE, score)),
        1,
    )

    category = next(
        (name for cutoff, name in CUTS if score >= cutoff),
        "Very High",
    )

    recommended_action = _action(
        score,
        overdue,
        p.get("recommended_actions", ""),
    )

    return {
        "lead_id": lead_id,
        "conversion_probability": f"{score:.0f}%",
        "conversion_risk": f"{100 - score:.0f}%",
        "conversion_score": score,
        "predicted_outcome": (
            "Likely to Convert"
            if score >= LIKELY_CUTOFF
            else "Unlikely to Convert"
        ),
        "risk_category": category,
        "key_conversion_factors": factors,
        "recommended_next_action": recommended_action,
    }
