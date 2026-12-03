def calculate_lead_score(issues, total_parameters):
    """
    Calculate Lead Score using Lighthouse issues only.
    Network analysis is not included.
    """
    if not issues:return {"Lead Score": 0,"Priority": "Cold"}
    issue_scores = []
    for issue in issues:
        score = issue.get("Score")
        if score is None:continue
        try:score = float(score)
        except (TypeError, ValueError):continue
        score = max(0.0, min(score, 1.0))
        issue_scores.append(score)
    if not issue_scores:return {"Lead Score": 0,"Priority": "Cold"}
    issue_count = len(issue_scores) # Number of issues
    # Severity of issues
    severity_score = sum((1 - score) * 100 for score in issue_scores)
    # Average severity
    average_severity = severity_score / issue_count
    # More issues = higher opportunity
    issue_count_score = (issue_count / total_parameters) * 100
    # Final Lead Score
    lead_score = round(average_severity * 0.60 + issue_count_score * 0.40)
    # Keep score between 0 and 100
    lead_score = max(0, min(lead_score, 100))
    # Priority
    if lead_score >= 75:priority = "Hot"
    elif lead_score >= 60:priority = "Warm"
    else:priority = "Cold"
    return {"Lead Score": lead_score,"Lead Priority": priority}