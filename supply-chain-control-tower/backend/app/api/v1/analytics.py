from __future__ import annotations

from typing import Optional

import pandas as pd
from fastapi import APIRouter
from fastapi import Query

from app.core.data_loader import excel_data_store
from app.models.schemas import KpiResponse

router = APIRouter()


def _shipment_delay_mask(shipments):
    status_column = next((column for column in ["Status", "status", "ShipmentStatus"] if column in shipments.columns), None)
    delay_column = next((column for column in ["DelayHours", "delay_hours", "Delay Hours"] if column in shipments.columns), None)

    if status_column:
        return shipments[status_column].astype(str).str.contains("delay|late|exception", case=False, na=False)

    if delay_column:
        return pd.to_numeric(shipments[delay_column], errors="coerce").fillna(0) > 0

    return shipments.index.to_series().notna()


def _normalize_optional_int(value: Optional[int]) -> Optional[int]:
    return value if value is not None else None


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(month: Optional[int] = Query(default=None, ge=1, le=12), year: Optional[int] = Query(default=None, ge=2000, le=2100), day: Optional[int] = Query(default=None, ge=1, le=31)) -> dict:
    shipments = excel_data_store.filter_by_month_year(excel_data_store.get("shipments"), "DispatchTime", month, year, day)
    orders = excel_data_store.filter_by_month_year(excel_data_store.get("orders"), "OrderDate", month, year, day)
    inventory = excel_data_store.get("inventory")

    total_shipments = int(len(shipments))
    delayed_shipments = int(_shipment_delay_mask(shipments).sum()) if total_shipments else 0
    on_time_shipments = max(total_shipments - delayed_shipments, 0)
    active_orders = int(len(orders))
    inventory_alerts = int(max(round(len(inventory) * 0.12), 0))
    delayed_rate = round((delayed_shipments / total_shipments), 2) if total_shipments else 0.0

    return {
        "total_shipments": total_shipments,
        "delayed_shipments": delayed_shipments,
        "on_time_shipments": on_time_shipments,
        "active_orders": active_orders,
        "inventory_alerts": inventory_alerts,
        "delayed_rate": delayed_rate,
    }


@router.get("/issues")
def get_issues(month: Optional[int] = Query(default=None, ge=1, le=12), year: Optional[int] = Query(default=None, ge=2000, le=2100), day: Optional[int] = Query(default=None, ge=1, le=31)) -> dict:
    issues = excel_data_store.get_shipment_issue_rows(month=month, year=year)
    if day is not None and not issues.empty and "DispatchTime" in issues.columns:
        issues = issues[pd.to_datetime(issues["DispatchTime"], errors="coerce").dt.day == day]

    if issues.empty:
        return {"items": []}

    items = [excel_data_store.build_issue_row(row) for _, row in issues.iterrows()]

    return {"items": items}


@router.get("/charts/trend")
def get_trend_chart(month: Optional[int] = Query(default=None, ge=1, le=12), year: Optional[int] = Query(default=None, ge=2000, le=2100), day: Optional[int] = Query(default=None, ge=1, le=31)) -> dict:
    shipments = excel_data_store.filter_by_month_year(excel_data_store.get("shipments"), "DispatchTime", month, year, day)

    if shipments.empty or "DispatchTime" not in shipments.columns:
        return {"items": []}

    chart_frame = shipments.copy()
    chart_frame["DispatchTime"] = pd.to_datetime(chart_frame["DispatchTime"], errors="coerce")
    chart_frame = chart_frame.dropna(subset=["DispatchTime"])
    chart_frame["date"] = chart_frame["DispatchTime"].dt.date.astype(str)

    trend_data = (
        chart_frame.groupby("date")
        .size()
        .reset_index(name="shipments")
        .sort_values("date")
        .to_dict(orient="records")
    )

    return {"items": trend_data}


@router.get("/charts/status")
def get_status_chart(month: Optional[int] = Query(default=None, ge=1, le=12), year: Optional[int] = Query(default=None, ge=2000, le=2100), day: Optional[int] = Query(default=None, ge=1, le=31)) -> dict:
    shipments = excel_data_store.filter_by_month_year(excel_data_store.get("shipments"), "DispatchTime", month, year, day)

    if shipments.empty:
        return {"items": []}

    status_column = next((column for column in ["ShipmentStatus", "Status", "status"] if column in shipments.columns), None)
    if not status_column:
        return {"items": []}

    status_data = (
        shipments.groupby(status_column)
        .size()
        .reset_index(name="value")
        .rename(columns={status_column: "name"})
        .sort_values("value", ascending=False)
        .to_dict(orient="records")
    )

    return {"items": status_data}
