
from datetime import date
from fastapi import FastAPI, HTTPException, Query

from src.services.monitoring_service import (
    get_control_runs,
    get_run_anomalies,
    get_run_summary
)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="RA Intelligence API",
    description="API de supervision des contrôles Revenue Assurance",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "application": "RA Intelligence",
        "status": "RUNNING",
        "version": "1.0.0"
    }


@app.get("/controls/runs")
def list_control_runs(
    execution_date: date | None = Query(default=None)
):
    return get_control_runs(execution_date=execution_date)


@app.get("/controls/runs/{run_id}/anomalies")
def list_run_anomalies(
    run_id: int,
    severity: str | None = Query(default=None)
):
    allowed_severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

    if run_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid control run ID"
        )

    if severity and severity not in allowed_severities:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity level"
        )

    return get_run_anomalies(
        run_id=run_id,
        severity=severity
    )


@app.get("/controls/runs/{run_id}/summary")
def get_control_summary(run_id: int):
    if run_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid control run ID"
        )

    return get_run_summary(run_id=run_id)
