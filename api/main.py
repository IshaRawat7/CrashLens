import os
from contextlib import asynccontextmanager
import pandas as pd

from engine.incident_grouper import group_incidents
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from database.db_manager import (
    initialize_database,
    get_connection,
    get_recent_events,
    get_recent_alerts,
    get_risk_history,
    get_event_counts,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="CrashLens AI API",
    description="Log monitoring, incident analysis and system risk monitoring API.",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGIN",
        "http://localhost:3000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "name": "CrashLens AI",
        "message": "Monitoring API is running",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1").fetchone()

        return {
            "status": "healthy",
            "database": "connected",
        }
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Database unavailable: {exc}",
        )



@app.get("/api/overview")
def get_overview():
    try:
        counts = get_event_counts()

        with get_connection() as conn:
            total_events = conn.execute(
                "SELECT COUNT(*) AS total FROM log_events"
            ).fetchone()["total"]

            total_alerts = conn.execute(
                "SELECT COUNT(*) AS total FROM alerts"
            ).fetchone()["total"]

        risks = get_risk_history(limit=1)

        return {
            "total_events": total_events,
            "total_alerts": total_alerts,
            "severity_counts": counts,
            "current_risk": risks[0] if risks else None,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/events")
def get_events(limit: int = Query(default=50, ge=1, le=500)):
    try:
        events = get_recent_events(limit=limit)

        return {
            "events": events,
            "count": len(events),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/alerts")
def get_alerts(limit: int = Query(default=50, ge=1, le=500)):
    try:
        alerts = get_recent_alerts(limit=limit)

        return {
            "alerts": alerts,
            "count": len(alerts),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
@app.get("/api/incidents")
def get_incidents(limit: int = Query(default=500, ge=1, le=2000)):
    try:
        events = get_recent_events(limit=limit)

        if not events:
            return {
                "incidents": [],
                "count": 0,
            }

        df = pd.DataFrame(events)
        incidents = group_incidents(df)

        return {
            "incidents": incidents.to_dict(orient="records"),
            "count": len(incidents),
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/risk-history")
def get_risks(limit: int = Query(default=50, ge=1, le=500)):
    try:
        risks = get_risk_history(limit=limit)

        return {
            "risk_history": risks,
            "count": len(risks),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
