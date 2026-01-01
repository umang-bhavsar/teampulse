import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  headers: {
    "X-API-Key": import.meta.env.VITE_API_KEY || "dev-key"
  }
});

export type SummaryResponse = {
  team_id: string;
  total_events: number;
  active_users: number;
  messages_sent: number;
  calls_started: number;
  calls_ended: number;
  events_per_minute: Array<{ minute: string; event_type: string; count: number }>;
};

export type TimeseriesPoint = {
  minute: string;
  event_type: string;
  count: number;
};

export async function fetchSummary(teamId: string) {
  const { data } = await api.get<SummaryResponse>("/api/metrics/summary", {
    params: { team_id: teamId }
  });
  return data;
}

export async function fetchTimeseries(teamId: string) {
  const { data } = await api.get<{ team_id: string; points: TimeseriesPoint[] }>(
    "/api/metrics/timeseries",
    { params: { team_id: teamId } }
  );
  return data;
}

export async function fetchEvents(params: Record<string, string | number | undefined>) {
  const { data } = await api.get("/api/events", { params });
  return data;
}

export async function ingestEvent(payload: Record<string, unknown>) {
  const { data } = await api.post("/api/events", payload);
  return data;
}

export async function healthCheck() {
  const { data } = await api.get("/health");
  return data;
}

export async function fetchSystemOverview() {
  const { data } = await api.get("/api/system/overview");
  return data;
}

export default api;
