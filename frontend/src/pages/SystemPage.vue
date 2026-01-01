<template>
  <div>
    <div class="topbar">
      <div>
        <h2>System Overview</h2>
        <p>Operational metrics for the ingestion engine.</p>
      </div>
      <button class="tag" @click="load">Refresh</button>
    </div>

    <div class="grid cards">
      <div class="card">
        <h3>Backend Status</h3>
        <div class="value">{{ overview?.status ?? "unknown" }}</div>
      </div>
      <div class="card">
        <h3>Total Events Processed</h3>
        <div class="value">{{ overview?.total_events_processed ?? 0 }}</div>
      </div>
      <div class="card">
        <h3>Cache Hit Ratio</h3>
        <div class="value">{{ overview?.cache_hit_ratio ?? 0 }}%</div>
      </div>
      <div class="card">
        <h3>Redis Memory</h3>
        <div class="value">{{ overview?.redis_used_memory ?? "n/a" }}</div>
      </div>
    </div>

    <div class="card" style="margin-top: 20px">
      <h3>Health Probe</h3>
      <p>Last checked: {{ health?.time ?? "-" }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { fetchSystemOverview, healthCheck } from "../lib/api";

const overview = ref<any>(null);
const health = ref<any>(null);

async function load() {
  overview.value = await fetchSystemOverview();
  health.value = await healthCheck();
}

onMounted(load);
</script>
