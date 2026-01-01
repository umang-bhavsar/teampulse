# TeamPulse

Team communication analytics platform with FastAPI + PostgreSQL + Redis + MongoDB + Vue 3.

## Quick start (Docker)

```bash
docker compose up --build
```

Services:
- API: `http://localhost:8000`
- Frontend: `http://localhost:5173`

Default API key: `dev-key` (sent as `X-API-Key`)

## Local development (optional)

Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

## Environment configuration

The backend is configured via environment variables:
- `DATABASE_URL`
- `REDIS_URL`
- `MONGO_URL`
- `API_KEY`
- `CACHE_TTL_SECONDS`
- `AGGREGATION_INTERVAL_SECONDS`

Frontend env (optional):
- `VITE_API_URL` (default `http://localhost:8000`)
- `VITE_API_KEY` (default `dev-key`)

## Sample event payload

```json
{
  "event_type": "MESSAGE_SENT",
  "user_id": "u123",
  "team_id": "teamA",
  "timestamp": "2026-01-15T10:22:30Z",
  "metadata": {
    "channel": "chat"
  }
}
```
