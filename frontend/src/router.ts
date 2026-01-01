import { createRouter, createWebHistory } from "vue-router";
import DashboardPage from "./pages/DashboardPage.vue";
import EventsPage from "./pages/EventsPage.vue";
import SystemPage from "./pages/SystemPage.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "dashboard", component: DashboardPage },
    { path: "/events", name: "events", component: EventsPage },
    { path: "/system", name: "system", component: SystemPage }
  ]
});

export default router;
