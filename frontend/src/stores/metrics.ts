import { defineStore } from "pinia";
import { fetchSummary, fetchTimeseries, type SummaryResponse, type TimeseriesPoint } from "../lib/api";

export const useMetricsStore = defineStore("metrics", {
  state: () => ({
    summary: null as SummaryResponse | null,
    points: [] as TimeseriesPoint[],
    loading: false,
    error: ""
  }),
  actions: {
    async refresh(teamId: string) {
      this.loading = true;
      this.error = "";
      try {
        const [summary, timeseries] = await Promise.all([
          fetchSummary(teamId),
          fetchTimeseries(teamId)
        ]);
        this.summary = summary;
        this.points = timeseries.points;
      } catch (err: any) {
        this.error = err?.message || "Failed to load metrics";
      } finally {
        this.loading = false;
      }
    }
  }
});
