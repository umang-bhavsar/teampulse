from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from app import models


def get_or_create_team(db: Session, team_id: str) -> models.Team:
    team = db.get(models.Team, team_id)
    if team:
        return team
    team = models.Team(id=team_id, name=team_id)
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


def get_or_create_user(db: Session, user_id: str, team_id: str) -> models.User:
    user = db.get(models.User, user_id)
    if user:
        return user
    user = models.User(id=user_id, team_id=team_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_event(db: Session, payload: Dict[str, Any], mongo_db=None) -> models.Event:
    get_or_create_team(db, payload["team_id"])
    get_or_create_user(db, payload["user_id"], payload["team_id"])
    event = models.Event(
        event_type=payload["event_type"],
        user_id=payload["user_id"],
        team_id=payload["team_id"],
        timestamp=payload["timestamp"],
        metadata=payload.get("metadata", {}),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    if mongo_db is not None:
        mongo_db.raw_events.insert_one({**payload, "sql_id": event.id})
    return event


def get_events(
    db: Session,
    team_id: str,
    event_type: Optional[str],
    user_id: Optional[str],
    start: Optional[datetime],
    end: Optional[datetime],
    limit: int,
    offset: int,
) -> List[models.Event]:
    query = select(models.Event).where(models.Event.team_id == team_id)
    if event_type:
        query = query.where(models.Event.event_type == event_type)
    if user_id:
        query = query.where(models.Event.user_id == user_id)
    if start:
        query = query.where(models.Event.timestamp >= start)
    if end:
        query = query.where(models.Event.timestamp <= end)
    query = query.order_by(models.Event.timestamp.desc()).limit(limit).offset(offset)
    return list(db.execute(query).scalars().all())


def compute_summary(db: Session, team_id: str) -> Dict[str, Any]:
    now = datetime.utcnow()
    window_start = now - timedelta(minutes=15)

    total_events = db.execute(
        select(func.count(models.Event.id)).where(models.Event.team_id == team_id)
    ).scalar_one()

    active_users = db.execute(
        select(func.count(func.distinct(models.Event.user_id))).where(
            models.Event.team_id == team_id,
            models.Event.timestamp >= window_start,
        )
    ).scalar_one()

    messages_sent = db.execute(
        select(func.count(models.Event.id)).where(
            models.Event.team_id == team_id,
            models.Event.event_type == "MESSAGE_SENT",
        )
    ).scalar_one()

    calls_started = db.execute(
        select(func.count(models.Event.id)).where(
            models.Event.team_id == team_id,
            models.Event.event_type == "CALL_STARTED",
        )
    ).scalar_one()

    calls_ended = db.execute(
        select(func.count(models.Event.id)).where(
            models.Event.team_id == team_id,
            models.Event.event_type == "CALL_ENDED",
        )
    ).scalar_one()

    events_per_minute = db.execute(
        text(
            """
            SELECT date_trunc('minute', timestamp) AS minute, event_type, COUNT(*) AS count
            FROM events
            WHERE team_id = :team_id AND timestamp >= :window_start
            GROUP BY minute, event_type
            ORDER BY minute ASC
            """
        ),
        {"team_id": team_id, "window_start": window_start},
    ).mappings().all()

    return {
        "team_id": team_id,
        "total_events": total_events,
        "active_users": active_users,
        "messages_sent": messages_sent,
        "calls_started": calls_started,
        "calls_ended": calls_ended,
        "events_per_minute": [dict(row) for row in events_per_minute],
    }


def compute_timeseries(db: Session, team_id: str) -> List[Dict[str, Any]]:
    window_start = datetime.utcnow() - timedelta(minutes=60)
    points = db.execute(
        text(
            """
            SELECT date_trunc('minute', timestamp) AS minute, event_type, COUNT(*) AS count
            FROM events
            WHERE team_id = :team_id AND timestamp >= :window_start
            GROUP BY minute, event_type
            ORDER BY minute ASC
            """
        ),
        {"team_id": team_id, "window_start": window_start},
    ).mappings().all()
    return [dict(row) for row in points]


def upsert_daily_metrics(db: Session, team_id: str, metrics: Dict[str, Any]) -> None:
    today = datetime.utcnow().date()
    existing = db.execute(
        select(models.DailyMetric).where(
            models.DailyMetric.team_id == team_id,
            models.DailyMetric.date == today,
        )
    ).scalar_one_or_none()
    if existing:
        existing.metrics = metrics
        db.commit()
        return
    record = models.DailyMetric(team_id=team_id, date=today, metrics=metrics)
    db.add(record)
    db.commit()
