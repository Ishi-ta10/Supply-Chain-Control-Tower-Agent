from __future__ import annotations


def handle_escalation(anomaly: dict, root_cause: dict, recommendation: dict) -> dict:
    severity = anomaly.get("severity", "low")
    confidence_score = int(root_cause.get("confidence_score", 80))
    escalate = severity in {"high", "critical"} or confidence_score >= 90

    return {
        "status": "escalated" if escalate else "monitor",
        "escalation_status": "Sent to Logistics Operations" if escalate else "Monitor without escalation",
        "owner": "Supply Chain Control Tower",
        "next_action": "Review delayed shipment and approve mitigation plan." if escalate else "Continue monitoring shipment progress.",
        "reference_priority": recommendation.get("priority", "medium"),
    }
