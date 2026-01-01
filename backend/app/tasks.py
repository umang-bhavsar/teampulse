from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import select
from app import crud, models
from app.db import SessionLocal
from app.settings import settings


def run_aggregation_cycle() -> None:
    db = SessionLocal()
    try:
        teams = db.execute(select(models.Team.id)).scalars().all()
        for team_id in teams:
            summary = crud.compute_summary(db, team_id)
            crud.upsert_daily_metrics(db, team_id, summary)
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_aggregation_cycle,
        "interval",
        seconds=settings.aggregation_interval_seconds,
        id="aggregation_job",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler
