def calculate_risk(speed_alert: bool, course_alert: bool, geofence_alert: bool, border_alert: bool):
    """
    Calculates the risk score based on triggered alerts.
    Speed Alert: 25 poin
    Course Alert: 25 poin
    Geofence Alert: 25 poin
    Border Alert: 25 poin
    """
    risk_score = 0
    if speed_alert: risk_score += 25
    if course_alert: risk_score += 25
    if geofence_alert: risk_score += 25
    if border_alert: risk_score += 25
    
    # Risk Level determination
    if risk_score <= 25:
        risk_level = "NORMAL"
    elif risk_score <= 50:
        risk_level = "LOW RISK"
    elif risk_score <= 75:
        risk_level = "MEDIUM RISK"
    else:
        risk_level = "HIGH RISK"
        
    spoofing_detected = risk_score >= 50
    
    return risk_score, risk_level, spoofing_detected
