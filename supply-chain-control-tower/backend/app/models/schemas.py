from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class InvestigationRequest(BaseModel):
    issue_id: Optional[str] = None
    shipment_id: Optional[str] = None
    delay_hours: Optional[float] = None
    origin_city: Optional[str] = None
    destination_city: Optional[str] = None
    carrier: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = Field(default=None, description="Freeform issue description")


class InvestigationResponse(BaseModel):
    anomaly: str
    root_cause: str
    confidence_score: int
    recommendations: list[str]
    escalation_status: str
    supporting_evidence: list[str]
    shipment_context: str


class KpiResponse(BaseModel):
    total_shipments: int
    delayed_shipments: int
    on_time_shipments: int
    active_orders: int
    inventory_alerts: int
    delayed_rate: float
