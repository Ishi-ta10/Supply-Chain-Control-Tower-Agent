from __future__ import annotations

import logging

from fastapi import APIRouter

from app.agents.aggregator import aggregate_business_context
from app.agents.anomaly import detect_anomaly
from app.agents.escalation import handle_escalation
from app.agents.recommendation import generate_recommendations
from app.agents.root_cause import determine_root_cause
from app.models.schemas import InvestigationRequest, InvestigationResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/investigate", response_model=InvestigationResponse)
def investigate_issue(request: InvestigationRequest) -> dict:
    request_context = request.model_dump(exclude_none=True)
    logger.info("Investigate request received shipment_id=%s issue_id=%s", request.shipment_id, request.issue_id)

    try:
        aggregator_result = aggregate_business_context(request_context)
        logger.info("Aggregator completed shipment_id=%s has_context=%s", request.shipment_id, bool(aggregator_result.get("shipment_record")))
        anomaly_result = detect_anomaly(aggregator_result)
        logger.info("Anomaly completed shipment_id=%s anomaly_type=%s", request.shipment_id, anomaly_result.get("anomaly_type"))
        root_cause_result = determine_root_cause(aggregator_result, anomaly_result)
        logger.info("Root cause completed shipment_id=%s root_cause=%s", request.shipment_id, root_cause_result.get("root_cause"))
        recommendation_result = generate_recommendations(aggregator_result, root_cause_result)
        escalation_result = handle_escalation(anomaly_result, root_cause_result, recommendation_result)

        return {
            "anomaly": str(anomaly_result.get("description", "Delay anomaly detected")),
            "root_cause": str(root_cause_result.get("root_cause", "Root cause could not be determined")),
            "confidence_score": int(root_cause_result.get("confidence_score", 80)),
            "recommendations": [str(item) for item in recommendation_result.get("recommendations", [])[:2]],
            "escalation_status": str(escalation_result.get("escalation_status", "Unknown")),
            "supporting_evidence": [str(item) for item in root_cause_result.get("supporting_evidence", [])],
            "shipment_context": str(aggregator_result.get("ai_context", "")),
        }
    except Exception as exc:
        logger.exception("Investigate pipeline failed shipment_id=%s", request.shipment_id)
        fallback_context = request_context.get("shipment_id", "unknown shipment")
        return {
            "anomaly": f"Investigation could not be completed for {fallback_context}",
            "root_cause": "Investigation pipeline temporarily unavailable",
            "confidence_score": 80,
            "recommendations": ["Retry investigation", "Review shipment data manually"],
            "escalation_status": "Pending review",
            "supporting_evidence": [str(exc)],
            "shipment_context": fallback_context,
        }
