from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class EventMetadata(BaseModel):
    channel: Optional[str] = None
    extra: Dict[str, Any] = Field(default_factory=dict)


class EventIn(BaseModel):
    event_type: str
    user_id: str
    team_id: str
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EventOut(EventIn):
    id: int


class SummaryMetrics(BaseModel):
    team_id: str
    total_events: int
    active_users: int
    messages_sent: int
    calls_started: int
    calls_ended: int
    events_per_minute: List[Dict[str, Any]]


class TimeseriesPoint(BaseModel):
    minute: datetime
    event_type: str
    count: int


class TimeseriesResponse(BaseModel):
    team_id: str
    points: List[TimeseriesPoint]
