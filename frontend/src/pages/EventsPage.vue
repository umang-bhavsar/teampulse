<template>
  <div>
    <div class="topbar">
      <div>
        <h2>Events Explorer</h2>
        <p>Inspect raw events with filters and quick search.</p>
      </div>
    </div>

    <div class="card" style="margin-bottom: 20px">
      <div class="filters">
        <select v-model="teamId">
          <option value="teamA">teamA</option>
          <option value="teamB">teamB</option>
          <option value="teamC">teamC</option>
        </select>
        <select v-model="eventType">
          <option value="">All types</option>
          <option value="MESSAGE_SENT">MESSAGE_SENT</option>
          <option value="CALL_STARTED">CALL_STARTED</option>
          <option value="CALL_ENDED">CALL_ENDED</option>
          <option value="STATUS_UPDATED">STATUS_UPDATED</option>
        </select>
        <input v-model="userId" placeholder="User ID" />
        <input v-model="limit" type="number" min="1" max="100" />
        <button @click="load" class="tag">Refresh</button>
      </div>
    </div>

    <div class="card">
      <table class="table">
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Event</th>
            <th>User</th>
            <th>Metadata</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="event in events" :key="event.id">
            <td>{{ new Date(event.timestamp).toLocaleString() }}</td>
            <td><span class="tag">{{ event.event_type }}</span></td>
            <td>{{ event.user_id }}</td>
            <td>{{ JSON.stringify(event.metadata) }}</td>
          </tr>
          <tr v-if="!events.length">
            <td colspan="4">No events yet. Try ingesting sample events.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { fetchEvents } from "../lib/api";

const teamId = ref("teamA");
const eventType = ref("");
const userId = ref("");
const limit = ref(25);
const events = ref<any[]>([]);

async function load() {
  events.value = await fetchEvents({
    team_id: teamId.value,
    event_type: eventType.value || undefined,
    user_id: userId.value || undefined,
    limit: limit.value
  });
}

onMounted(load);
</script>
