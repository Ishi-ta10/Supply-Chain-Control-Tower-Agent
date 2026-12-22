from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv  # pyright: ignore[reportMissingImports]

from app.api.v1.analytics import router as analytics_router
from app.api.v1.investigate import router as investigate_router
from app.core.data_loader import excel_data_store


load_dotenv(Path(__file__).resolve().parents[1] / ".env")
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    excel_data_store.load_all()
    yield


app = FastAPI(title="AI Powered Supply Chain Control Tower", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analytics_router, prefix="/api/v1", tags=["analytics"])
app.include_router(investigate_router, prefix="/api/v1", tags=["investigate"])


@app.get("/")
def health_check() -> dict:
    return {"status": "ok", "service": "supply-chain-control-tower-backend"}
