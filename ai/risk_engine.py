def decide(risk_score_0_to_1: float) -> str:
    if risk_score_0_to_1 > 0.8:
        return "BLOCK"
    elif risk_score_0_to_1 > 0.5:
        return "CHALLENGE"
    return "ALLOW"
