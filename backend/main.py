"""Calc-Desk FastAPI application entry point."""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routers.currency import router as currency_router

from backend.routers.financial import router as financial_router
from backend.routers.scientific import router as scientific_router
from backend.routers.timezone import router as timezone_router

app = FastAPI(
    title="Calc-Desk API",
    description="Python-powered scientific, financial, currency and time-zone calculators.",
    version="2.3.0",
)

allowed_origins = [item.strip() for item in os.getenv("CALCDESK_CORS_ORIGINS", "").split(",") if item.strip()]
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Accept"],
    )

for router in (scientific_router, financial_router, currency_router, timezone_router):
    app.include_router(router)


@app.get("/api/health", tags=["System"])
def health():
    return {"status": "ok", "message": "Calc-Desk Python backend is running.", "version": app.version}


@app.get("/api", tags=["System"])
def api_index():
    return {
        "name": "Calc-Desk API",
        "version": app.version,
        "docs": "/docs",
        "endpoints": [
            "POST /api/scientific/calculate",
            "POST /api/financial/calculate",
            "GET /api/currency/convert",
            "GET /api/timezone/convert",
        ],
    }


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
