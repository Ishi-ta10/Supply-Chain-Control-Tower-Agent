from __future__ import annotations

from pathlib import Path
from typing import Dict
import os

import logging
import pandas as pd


logger = logging.getLogger(__name__)


class ExcelDataStore:
    def __init__(self, base_path: str | Path | None = None) -> None:
        configured_path = base_path or os.getenv("SUPPLY_CHAIN_DATA_DIR")
        self.base_path = Path(configured_path) if configured_path else Path(__file__).resolve().parents[4]
        self.dataframes: Dict[str, pd.DataFrame] = {}

    def _load_excel(self, filename: str, date_columns: list[str]) -> pd.DataFrame:
        file_path = self.base_path / filename
        if not file_path.exists():
            logger.warning("Excel data file not found: %s", file_path)
            return pd.DataFrame()

        dataframe = pd.read_excel(file_path)
        for column_name in date_columns:
            if column_name in dataframe.columns:
                dataframe[column_name] = pd.to_datetime(dataframe[column_name], errors="coerce")
        return dataframe

    def load_all(self) -> Dict[str, pd.DataFrame]:
        loaded: Dict[str, pd.DataFrame] = {
            "suppliers": self._load_excel("Suppliers_India.xlsx", []),
            "products": self._load_excel("Products.xlsx", []),
            "warehouses": self._load_excel("Warehouses.xlsx", []),
            "vehicles": self._load_excel("Vehicles.xlsx", []),
            "inventory": self._load_excel("Inventory.xlsx", []),
            "orders": self._load_excel("Orders.xlsx", ["OrderDate"]),
            "shipments": self._load_excel("Shipments.xlsx", ["DispatchTime"]),
            "business_events": self._load_excel("BusinessEvents.xlsx", ["Timestamp"]),
        }
        self.dataframes = loaded
        return loaded

    def get(self, key: str) -> pd.DataFrame:
        return self.dataframes.get(key, pd.DataFrame())

    def _find_column(self, dataframe: pd.DataFrame, candidates: list[str]) -> str | None:
        return next((column for column in candidates if column in dataframe.columns), None)

    def _first_value(self, row: dict, candidates: list[str]) -> object:
        for column_name in candidates:
            value = row.get(column_name)
            if value is not None and not pd.isna(value):
                return value
        return None

    def get_row_by_value(self, key: str, column_candidates: list[str], value: object) -> dict:
        dataframe = self.get(key)
        if dataframe.empty or value is None:
            return {}

        for column_name in column_candidates:
            if column_name in dataframe.columns:
                matches = dataframe[dataframe[column_name].astype(str).str.casefold() == str(value).casefold()]
                if not matches.empty:
                    return matches.iloc[0].to_dict()

        return {}

    def get_row_by_id(self, key: str, value: object, candidates: list[str]) -> dict:
        return self.get_row_by_value(key, candidates, value)

    def get_warehouse_summary(self, warehouse_id: object) -> dict:
        warehouse = self.get_row_by_id("warehouses", warehouse_id, ["WarehouseID", "WarehouseId", "warehouse_id"])
        if not warehouse:
            return {}

        return {
            "warehouse_id": self._first_value(warehouse, ["WarehouseID", "WarehouseId", "warehouse_id"]),
            "warehouse_name": self._first_value(warehouse, ["WarehouseName", "warehouse_name"]),
            "city": self._first_value(warehouse, ["City", "city"]),
            "state": self._first_value(warehouse, ["State", "state"]),
            "capacity": self._first_value(warehouse, ["Capacity", "capacity"]),
            "operational_status": self._first_value(warehouse, ["OperationalStatus", "operational_status"]),
        }

    def get_shipments_filtered(self, month: int | None = None, year: int | None = None, day: int | None = None) -> pd.DataFrame:
        shipments = self.get("shipments")
        if shipments.empty or "DispatchTime" not in shipments.columns:
            return shipments

        filtered = shipments.copy()
        filtered["DispatchTime"] = pd.to_datetime(filtered["DispatchTime"], errors="coerce")
        filtered = filtered.dropna(subset=["DispatchTime"])

        if month is not None:
            filtered = filtered[filtered["DispatchTime"].dt.month == month]
        if year is not None:
            filtered = filtered[filtered["DispatchTime"].dt.year == year]
        if day is not None:
            filtered = filtered[filtered["DispatchTime"].dt.day == day]

        return filtered

    def get_investigation_context(self, shipment_id: str | None) -> dict:
        shipment = self.get_row_by_value("shipments", ["shipment_id", "ShipmentID", "Shipment Id", "Shipment Id"], shipment_id)
        order_id = shipment.get("order_id") or shipment.get("OrderID") or shipment.get("orderId")
        order = self.get_row_by_value("orders", ["order_id", "OrderID", "Order Id"], order_id)

        product_id = order.get("product_id") or order.get("ProductID") or shipment.get("product_id")
        product = self.get_row_by_value("products", ["product_id", "ProductID", "Product Id"], product_id)

        supplier_id = product.get("supplier_id") or product.get("SupplierID") or order.get("supplier_id")
        supplier = self.get_row_by_value("suppliers", ["supplier_id", "SupplierID", "Supplier Id"], supplier_id)

        origin_warehouse_id = shipment.get("origin_warehouse_id") or shipment.get("OriginWarehouseID")
        destination_warehouse_id = shipment.get("destination_warehouse_id") or shipment.get("DestinationWarehouseID")
        origin_warehouse = self.get_row_by_value("warehouses", ["warehouse_id", "WarehouseID", "Warehouse Id"], origin_warehouse_id)
        destination_warehouse = self.get_row_by_value("warehouses", ["warehouse_id", "WarehouseID", "Warehouse Id"], destination_warehouse_id)

        vehicle_id = shipment.get("vehicle_id") or shipment.get("VehicleID")
        vehicle = self.get_row_by_value("vehicles", ["vehicle_id", "VehicleID", "Vehicle Id"], vehicle_id)

        business_events = self.get("business_events")
        event_count = int(len(business_events))

        return {
            "shipment": shipment,
            "order": order,
            "product": product,
            "supplier": supplier,
            "origin_warehouse": origin_warehouse,
            "destination_warehouse": destination_warehouse,
            "vehicle": vehicle,
            "business_event_count": event_count,
        }

    def filter_by_month_year(self, dataframe: pd.DataFrame, date_column: str, month: int | None, year: int | None, day: int | None = None) -> pd.DataFrame:
        if dataframe.empty or date_column not in dataframe.columns:
            return dataframe

        filtered = dataframe.copy()
        filtered[date_column] = pd.to_datetime(filtered[date_column], errors="coerce")

        if month is not None:
            filtered = filtered[filtered[date_column].dt.month == month]
        if year is not None:
            filtered = filtered[filtered[date_column].dt.year == year]
        if day is not None:
            filtered = filtered[filtered[date_column].dt.day == day]

        return filtered

    def get_shipment_issue_rows(self, month: int | None = None, year: int | None = None) -> pd.DataFrame:
        shipments = self.get_shipments_filtered(month=month, year=year)
        if shipments.empty:
            return shipments

        status_column = next((column for column in ["Status", "status", "ShipmentStatus"] if column in shipments.columns), None)
        delay_column = next((column for column in ["DelayHours", "delay_hours", "Delay Hours"] if column in shipments.columns), None)

        if status_column:
            delayed_mask = shipments[status_column].astype(str).str.contains("delay|late|exception", case=False, na=False)
        elif delay_column:
            delayed_mask = pd.to_numeric(shipments[delay_column], errors="coerce").fillna(0) > 0
        else:
            delayed_mask = pd.Series([True] * len(shipments), index=shipments.index)

        return shipments.loc[delayed_mask].copy()

    def build_issue_row(self, row: pd.Series) -> dict:
        shipment_id = row.get("ShipmentID") or row.get("shipment_id")
        origin_warehouse_id = row.get("OriginWarehouseID") or row.get("origin_warehouse_id")
        destination_warehouse_id = row.get("DestinationWarehouseID") or row.get("destination_warehouse_id")

        origin_warehouse = self.get_warehouse_summary(origin_warehouse_id)
        destination_warehouse = self.get_warehouse_summary(destination_warehouse_id)

        return {
            "shipment_id": shipment_id,
            "order_id": row.get("OrderID") or row.get("order_id"),
            "product_id": row.get("ProductID") or row.get("product_id"),
            "vehicle_id": row.get("VehicleID") or row.get("vehicle_id"),
            "dispatch_time": row.get("DispatchTime").isoformat() if not pd.isna(row.get("DispatchTime")) else None,
            "delay_hours": float(row.get("DelayHours")) if not pd.isna(row.get("DelayHours")) else None,
            "status": row.get("ShipmentStatus") or row.get("Status") or row.get("status"),
            "quantity": float(row.get("Quantity")) if not pd.isna(row.get("Quantity")) else None,
            "origin_warehouse_id": origin_warehouse_id,
            "destination_warehouse_id": destination_warehouse_id,
            "origin_warehouse_name": origin_warehouse.get("warehouse_name"),
            "origin_city": origin_warehouse.get("city"),
            "destination_warehouse_name": destination_warehouse.get("warehouse_name"),
            "destination_city": destination_warehouse.get("city"),
        }

    def get_shipment_record(self, shipment_id: object) -> dict:
        shipment = self.get_row_by_id("shipments", shipment_id, ["ShipmentID", "ShipmentId", "shipment_id"])
        if not shipment:
            logger.warning("No shipment row found for shipment_id=%s", shipment_id)
            return {}

        product_id = shipment.get("ProductID") or shipment.get("product_id")
        vehicle_id = shipment.get("VehicleID") or shipment.get("vehicle_id")
        order_id = shipment.get("OrderID") or shipment.get("order_id")
        origin_warehouse_id = shipment.get("OriginWarehouseID") or shipment.get("origin_warehouse_id")
        destination_warehouse_id = shipment.get("DestinationWarehouseID") or shipment.get("destination_warehouse_id")

        order = self.get_row_by_id("orders", order_id, ["OrderID", "OrderId", "order_id"])
        product = self.get_row_by_id("products", product_id, ["ProductID", "ProductId", "product_id"])
        vehicle = self.get_row_by_id("vehicles", vehicle_id, ["VehicleID", "VehicleId", "vehicle_id"])
        origin_warehouse = self.get_warehouse_summary(origin_warehouse_id)
        destination_warehouse = self.get_warehouse_summary(destination_warehouse_id)

        inventory_df = self.get("inventory")
        inventory_records = []
        if not inventory_df.empty:
            inventory_mask = pd.Series([True] * len(inventory_df), index=inventory_df.index)
            if product_id is not None and "ProductID" in inventory_df.columns:
                inventory_mask &= inventory_df["ProductID"].astype(str).str.casefold() == str(product_id).casefold()
            if origin_warehouse_id is not None and "WarehouseID" in inventory_df.columns:
                inventory_mask &= inventory_df["WarehouseID"].astype(str).str.casefold() == str(origin_warehouse_id).casefold()
            inventory_records = inventory_df.loc[inventory_mask].to_dict(orient="records")

        business_events = self.get("business_events")
        event_records = business_events.to_dict(orient="records") if not business_events.empty else []

        return {
            "shipment": shipment,
            "order": order,
            "product": product,
            "vehicle": vehicle,
            "origin_warehouse": origin_warehouse,
            "destination_warehouse": destination_warehouse,
            "inventory": inventory_records,
            "business_events": event_records,
        }


excel_data_store = ExcelDataStore()
