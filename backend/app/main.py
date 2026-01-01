from datetime import datetime
from typing import Optional
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app import crud, models, schemas
from app.cache import cache_get, cache_set, redis_client
from app.db import engine, get_db
from app.settings import settings
from app.tasks import start_scheduler

app = FastAPI(title="TeamPulse API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)

mongo_client = MongoClient(settings.mongo_url)
mongo_db = mongo_client.teampulse

scheduler = None


def require_api_key(x_api_key: str = Header(...)) -> None:
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.on_event("startup")
def on_startup() -> None:
    models.Base.metadata.create_all(bind=engine)
    global scheduler
    scheduler = start_scheduler()


@app.on_event("shutdown")
def on_shutdown() -> None:
    if scheduler:
        scheduler.shutdown()
    mongo_client.close()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@app.post("/api/events", response_model=schemas.EventOut, dependencies=[Depends(require_api_key)])
def ingest_event(payload: schemas.EventIn, response: Response, db: Session = Depends(get_db)):
    event = crud.create_event(db, payload.model_dump(), mongo_db)
    summary = crud.compute_summary(db, payload.team_id)
    cache_set(f"summary:{payload.team_id}", summary, settings.cache_ttl_seconds)
    response.status_code = 201
    return event


@app.get("/api/metrics/summary", response_model=schemas.SummaryMetrics, dependencies=[Depends(require_api_key)])
def metrics_summary(team_id: str, db: Session = Depends(get_db)):
    cache_key = f"summary:{team_id}"
    cached = cache_get(cache_key)
    if cached:
        return cached
    summary = crud.compute_summary(db, team_id)
    cache_set(cache_key, summary, settings.cache_ttl_seconds)
    return summary


@app.get("/api/metrics/timeseries", response_model=schemas.TimeseriesResponse, dependencies=[Depends(require_api_key)])
def metrics_timeseries(team_id: str, db: Session = Depends(get_db)):
    cache_key = f"timeseries:{team_id}"
    cached = cache_get(cache_key)
    if cached:
        return cached
    points = crud.compute_timeseries(db, team_id)
    payload = {"team_id": team_id, "points": points}
    cache_set(cache_key, payload, settings.cache_ttl_seconds)
    return payload


@app.get("/api/events", response_model=list[schemas.EventOut], dependencies=[Depends(require_api_key)])
def list_events(
    team_id: str,
    event_type: Optional[str] = None,
    user_id: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    return crud.get_events(db, team_id, event_type, user_id, start, end, limit, offset)


@app.get("/api/system/overview", dependencies=[Depends(require_api_key)])
def system_overview(db: Session = Depends(get_db)) -> dict:
    total_events = db.execute(select(func.count(models.Event.id))).scalar_one()
    info = redis_client.info()
    hits = info.get("keyspace_hits", 0)
    misses = info.get("keyspace_misses", 0)
    ratio = round((hits / (hits + misses)) * 100, 2) if (hits + misses) > 0 else 0.0
    return {
        "status": "ok",
        "total_events_processed": total_events,
        "cache_hit_ratio": ratio,
        "redis_used_memory": info.get("used_memory_human", "n/a"),
    }
