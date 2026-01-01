<template>
  <div>
    <div class="topbar">
      <div>
        <h2>Realtime Activity</h2>
        <p>Pulse check on team communications across channels.</p>
      </div>
      <div class="filters">
        <select v-model="teamId">
          <option value="teamA">teamA</option>
          <option value="teamB">teamB</option>
          <option value="teamC">teamC</option>
        </select>
      </div>
    </div>

    <div v-if="store.loading" class="grid cards">
      <div class="card" v-for="n in 4" :key="n">
        <div class="loader"></div>
      </div>
    </div>

    <div v-else class="grid cards">
      <div class="card">
        <h3>Total Events</h3>
        <div class="value">{{ store.summary?.total_events ?? 0 }}</div>
      </div>
      <div class="card">
        <h3>Active Users (15m)</h3>
        <div class="value">{{ store.summary?.active_users ?? 0 }}</div>
      </div>
      <div class="card">
        <h3>Messages Sent</h3>
        <div class="value">{{ store.summary?.messages_sent ?? 0 }}</div>
      </div>
      <div class="card">
        <h3>Calls Started</h3>
        <div class="value">{{ store.summary?.calls_started ?? 0 }}</div>
      </div>
    </div>

    <div v-if="store.error" class="card" style="margin-top: 20px">
      {{ store.error }}
    </div>

    <div class="card chart-panel" style="margin-top: 20px">
      <div class="topbar">
        <div>
          <h2>Events Per Minute</h2>
          <p>Rolling 60-minute signal per event type.</p>
        </div>
        <span class="status-chip">Auto-refresh: 5s</span>
      </div>
      <LineChart :points="store.points" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref, watch } from "vue";
import { useMetricsStore } from "../stores/metrics";
import LineChart from "../components/LineChart.vue";

const store = useMetricsStore();
const teamId = ref("teamA");
let timer: number | undefined;

async function load() {
  await store.refresh(teamId.value);
}

onMounted(() => {
  load();
  timer = window.setInterval(load, 5000);
});

watch(teamId, () => load());

onBeforeUnmount(() => {
  if (timer) window.clearInterval(timer);
});
</script>
