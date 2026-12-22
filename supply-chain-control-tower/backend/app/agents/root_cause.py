from __future__ import annotations

import json
import os
import logging

from fastapi import HTTPException
from openai import OpenAI  # pyright: ignore[reportMissingImports]


logger = logging.getLogger(__name__)


def _parse_json_payload(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start_index = content.find("{")
        end_index = content.rfind("}")
        if start_index != -1 and end_index != -1 and end_index > start_index:
            return json.loads(content[start_index : end_index + 1])
        raise


def _fallback_root_cause(context: dict) -> dict:
    shipment_record = context.get("shipment_record", {})
    shipment = shipment_record.get("shipment", {})
    vehicle_status = str(shipment_record.get("vehicle_status", "")).casefold()
    overloaded = bool(shipment_record.get("overloaded"))
    inventory_records = shipment_record.get("inventory", []) or []
    warehouses = [shipment_record.get("origin_warehouse", {}), shipment_record.get("destination_warehouse", {})]
    delay_hours = float(shipment.get("DelayHours") or context.get("request_context", {}).get("delay_hours") or 0)

    if any(token in vehicle_status for token in ["mainten", "repair", "broken", "offline"]):
        return {
            "root_cause": "Vehicle breakdown or maintenance hold",
            "confidence_score": 98,
            "supporting_evidence": ["Vehicle status indicates maintenance or repair", "Assigned vehicle is unavailable for dispatch"],
        }

    if overloaded:
        return {
            "root_cause": "Vehicle overload",
            "confidence_score": 97,
            "supporting_evidence": ["Shipment weight exceeds vehicle capacity", "Load planning violated capacity threshold"],
        }

    if inventory_records:
        first_inventory = inventory_records[0]
        available_stock = float(first_inventory.get("AvailableStock") or first_inventory.get("CurrentStock") or 0)
        reserved_stock = float(first_inventory.get("ReservedStock") or 0)
        if available_stock <= 0 or available_stock < float(shipment.get("Quantity") or 0):
            return {
                "root_cause": "Inventory shortage at source warehouse",
                "confidence_score": 95,
                "supporting_evidence": [
                    f"Available stock is {available_stock:g}",
                    f"Shipment quantity is {float(shipment.get('Quantity') or 0):g}",
                    f"Reserved stock is {reserved_stock:g}",
                ],
            }

    origin_status = str(warehouses[0].get("operational_status") or warehouses[0].get("OperationalStatus") or "").casefold() if warehouses and warehouses[0] else ""
    destination_status = str(warehouses[1].get("operational_status") or warehouses[1].get("OperationalStatus") or "").casefold() if len(warehouses) > 1 and warehouses[1] else ""
    if any(token in origin_status for token in ["mainten", "closed", "down", "suspend"]) or any(token in destination_status for token in ["mainten", "closed", "down", "suspend"]):
        return {
            "root_cause": "Warehouse operational disruption",
            "confidence_score": 94,
            "supporting_evidence": ["One of the warehouses is not operational", "Dispatch or receiving path is blocked"],
        }

    return {
        "root_cause": "Weather delay",
        "confidence_score": 88,
        "supporting_evidence": [f"Delay recorded at {delay_hours:g} hours", "No stronger table-based root cause detected"],
    }


def determine_root_cause(context: dict, anomaly: dict) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    model = os.getenv("OPENAI_CHAT_MODEL", "qwen-3.6-27b")

    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured")

    client = OpenAI(api_key=api_key, base_url=base_url)
    shipment_record = context.get("shipment_record", {})
    fallback = _fallback_root_cause(context)
    prompt_context = {
        "request": context.get("request_context", {}),
        "aggregated_context": context.get("excel_context", {}),
        "shipment_record": shipment_record,
        "rich_context": context.get("ai_context", ""),
        "deterministic_root_cause": fallback,
        "anomaly": anomaly,
    }

    system_prompt = (
        "You are the Root Cause Analysis Agent in a Microsoft Agentic Framework workflow for supply chain investigations. "
        "Use the supplied deterministic_root_cause as the primary answer when it clearly explains the issue. "
        "Return only JSON with keys root_cause, confidence_score, supporting_evidence. "
        "The confidence_score must be an integer from 80 to 99. "
        "supporting_evidence must be a JSON array of short strings."
    )

    try:
        logger.info(
            "Root cause analysis start shipment_id=%s anomaly_type=%s vehicle_status=%s overloaded=%s",
            context.get("shipment_id", "unknown"),
            anomaly.get("anomaly_type", "unknown"),
            shipment_record.get("vehicle_status", "unknown"),
            shipment_record.get("overloaded", False),
        )
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(prompt_context, ensure_ascii=False, default=str)},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        payload = _parse_json_payload(content)
        root_cause = str(payload.get("root_cause") or "").strip() or fallback["root_cause"]
        confidence_score = int(payload.get("confidence_score", fallback["confidence_score"]))
        supporting_evidence = payload.get("supporting_evidence", fallback["supporting_evidence"])
        logger.info(
            "Root cause analysis success shipment_id=%s root_cause=%s confidence=%s",
            context.get("shipment_id", "unknown"),
            root_cause,
            confidence_score,
        )
    except Exception as exc:
        logger.exception("Root cause analysis failed for shipment_id=%s", context.get("shipment_id", "unknown"))
        root_cause = fallback["root_cause"]
        confidence_score = fallback["confidence_score"]
        supporting_evidence = fallback["supporting_evidence"]
        supporting_evidence = [*supporting_evidence, f"LLM fallback used: {exc}"]

    return {
        "status": "root_cause_identified",
        "root_cause": root_cause,
        "confidence_score": confidence_score,
        "supporting_evidence": supporting_evidence,
        "explanation": root_cause,
        "linked_anomaly": anomaly.get("anomaly_type", "unknown"),
    }
