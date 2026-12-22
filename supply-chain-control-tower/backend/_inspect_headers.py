import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parents[2]
files = [
    "Shipments.xlsx",
    "Orders.xlsx",
    "Products.xlsx",
    "Warehouses.xlsx",
    "Vehicles.xlsx",
    "Inventory.xlsx",
    "BusinessEvents.xlsx",
    "Suppliers_India.xlsx",
]

for name in files:
    path = base / name
    if not path.exists():
        print(f"{name}: missing")
        continue
    df = pd.read_excel(path)
    print(name)
    print(list(df.columns))
