from __future__ import annotations

from typing import Any

from app.core.data_loader import excel_data_store


def aggregate_business_context(request: dict) -> dict:
    shipment_id = request.get("shipment_id")
    excel_context = excel_data_store.get_shipment_record(shipment_id)

    shipment = excel_context.get("shipment", {})
    product = excel_context.get("product", {})
    vehicle = excel_context.get("vehicle", {})
    origin_warehouse = excel_context.get("origin_warehouse", {})
    destination_warehouse = excel_context.get("destination_warehouse", {})

    quantity = float(shipment.get("Quantity") or shipment.get("quantity") or request.get("quantity") or 0)
    delay_hours = float(shipment.get("DelayHours") or shipment.get("delay_hours") or request.get("delay_hours") or 0)
    product_name = product.get("ProductName") or product.get("product_name") or request.get("product_name") or "unknown product"
    weight_kg = float(product.get("Weight_kg") or product.get("weight_kg") or request.get("weight_kg") or 0)
    total_weight = quantity * weight_kg

    capacity = float(vehicle.get("CapacityTons") or vehicle.get("capacity_tons") or vehicle.get("Capacity") or request.get("vehicle_capacity") or 0)
    vehicle_capacity_kg = capacity * 1000 if capacity and capacity < 100 else capacity
    vehicle_status = vehicle.get("CurrentStatus") or vehicle.get("current_status") or request.get("vehicle_status") or "unknown"
    vehicle_type = vehicle.get("VehicleType") or vehicle.get("vehicle_type") or request.get("vehicle_type") or "unknown"

    overloaded = bool(vehicle_capacity_kg and total_weight and total_weight > vehicle_capacity_kg)

    ai_context = (
        f"Shipment {shipment_id} is delayed by {delay_hours:g} hours. "
        f"It was carrying {quantity:g} units of {product_name} (Total weight: {total_weight:.2f}kg). "
        f"It was assigned to Vehicle {shipment.get('VehicleID') or shipment.get('vehicle_id') or request.get('vehicle_id') or 'unknown'} "
        f"(Type: {vehicle_type}, Capacity: {vehicle_capacity_kg:.2f}kg, Current Status: {vehicle_status}). "
        f"Origin Warehouse: {origin_warehouse.get('warehouse_name') or origin_warehouse.get('city') or shipment.get('OriginWarehouseID')}. "
        f"Destination Warehouse: {destination_warehouse.get('warehouse_name') or destination_warehouse.get('city') or shipment.get('DestinationWarehouseID')}. "
        f"Overloaded: {'yes' if overloaded else 'no'}."
    )

    shipment_record: dict[str, Any] = {
        "shipment_id": shipment_id,
        "quantity": quantity,
        "delay_hours": delay_hours,
        "product_name": product_name,
        "weight_kg": weight_kg,
        "total_weight_kg": total_weight,
        "vehicle_id": shipment.get("VehicleID") or shipment.get("vehicle_id") or request.get("vehicle_id"),
        "vehicle_type": vehicle_type,
        "vehicle_capacity_kg": vehicle_capacity_kg,
        "vehicle_status": vehicle_status,
        "origin_warehouse": origin_warehouse,
        "destination_warehouse": destination_warehouse,
        "overloaded": overloaded,
    }

    return {
        "status": "aggregated",
        "shipment_id": shipment_id,
        "context_summary": ai_context,
        "key_signals": [
            f"Shipment status: {shipment.get('ShipmentStatus') or request.get('status', 'unknown')}",
            f"Delay hours: {delay_hours:g}",
            f"Origin warehouse: {origin_warehouse.get('warehouse_name') or origin_warehouse.get('city') or shipment.get('OriginWarehouseID')}",
            f"Destination warehouse: {destination_warehouse.get('warehouse_name') or destination_warehouse.get('city') or shipment.get('DestinationWarehouseID')}",
        ],
        "excel_context": excel_context,
        "shipment_record": shipment_record,
        "ai_context": ai_context,
        "request_context": request,
    }
