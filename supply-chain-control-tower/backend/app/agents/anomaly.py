from __future__ import annotations

import logging


logger = logging.getLogger(__name__)


def detect_anomaly(context: dict) -> dict:
    shipment_record = context.get("shipment_record", {})
    shipment = shipment_record.get("shipment", {})
    vehicle = shipment_record.get("vehicle", {})
    product = shipment_record.get("product", {})
    inventory = shipment_record.get("inventory", [])

    delay_hours = float(shipment.get("DelayHours") or shipment.get("delay_hours") or context.get("request_context", {}).get("delay_hours") or 0)
    shipment_status = str(shipment.get("ShipmentStatus") or shipment.get("Status") or context.get("request_context", {}).get("status") or "unknown")
    vehicle_status = str(vehicle.get("CurrentStatus") or vehicle.get("current_status") or "unknown")
    quantity = float(shipment.get("Quantity") or context.get("request_context", {}).get("quantity") or 0)
    weight_kg = float(product.get("Weight_kg") or context.get("request_context", {}).get("weight_kg") or 0)
    total_weight = float(shipment_record.get("quantity", quantity) * shipment_record.get("weight_kg", weight_kg))
    vehicle_capacity = float(shipment_record.get("vehicle_capacity_kg") or vehicle.get("CapacityTons") or vehicle.get("Capacity") or 0)
    if vehicle.get("CapacityTons") and vehicle_capacity and vehicle_capacity < 100:
        vehicle_capacity *= 1000

    inventory_available = None
    if inventory:
        first_inventory = inventory[0]
        inventory_available = first_inventory.get("AvailableStock") or first_inventory.get("CurrentStock") or first_inventory.get("available_stock")

    rule = "shipment_delay"
    evidence = [
        f"Delay hours: {delay_hours:g}",
        f"Shipment status: {shipment_status}",
        f"Vehicle status: {vehicle_status}",
        f"Vehicle capacity (kg): {vehicle_capacity:g}",
        f"Total shipment weight (kg): {total_weight:g}",
    ]

    description = "Shipment delay detected against SLA."
    severity = "medium"

    if any(token in vehicle_status.casefold() for token in ["mainten", "repair", "out of service", "broken", "offline"]):
        rule = "vehicle_maintenance"
        severity = "high"
        description = "Shipment delayed because the assigned vehicle is under maintenance or unavailable."
    elif vehicle_capacity and total_weight and total_weight > vehicle_capacity:
        rule = "vehicle_overload"
        severity = "high"
        description = "Shipment delayed because the assigned vehicle was overloaded beyond capacity."
    elif inventory_available is not None and quantity > 0 and float(inventory_available) < quantity:
        rule = "inventory_shortage"
        severity = "medium"
        description = "Shipment anomaly tied to inventory shortage at the source warehouse."
    elif delay_hours >= 6 or shipment_status.casefold() in {"delayed", "late", "exception"}:
        severity = "high" if delay_hours >= 12 else "medium"
        description = "Shipment delay detected against SLA."
    else:
        rule = "no_material_anomaly"
        severity = "low"
        description = "No material shipment anomaly detected from the current workbook context."

    logger.info(
        "Anomaly decision shipment_id=%s rule=%s severity=%s delay_hours=%s status=%s",
        context.get("shipment_id", "unknown"),
        rule,
        severity,
        delay_hours,
        shipment_status,
    )

    return {
        "status": "anomaly_detected" if rule != "no_material_anomaly" else "no_anomaly",
        "anomaly_type": rule,
        "severity": severity,
        "description": description,
        "evidence": evidence,
        "context_ref": context.get("shipment_id", "unknown"),
    }
