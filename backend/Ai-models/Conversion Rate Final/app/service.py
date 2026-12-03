from app.scoring import MODEL_TYPE, MODEL_VERSION, NOTE, score_lead


def predict(payload):
    """Run deterministic lead scoring using only the flat ten-field request."""
    result = score_lead(payload)
    result.update(
        analysis_mode="rules",
        llm_status="disabled",
        model_version=MODEL_VERSION,
        model_type=MODEL_TYPE,
        confidence_note=NOTE,
    )
    return result
