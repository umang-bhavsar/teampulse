<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="logo">
        <span>TeamPulse</span>
        <h1>Command Center</h1>
      </div>
      <nav class="nav">
        <RouterLink to="/">Dashboard</RouterLink>
        <RouterLink to="/events">Events Explorer</RouterLink>
        <RouterLink to="/system">System Overview</RouterLink>
      </nav>
    </aside>
    <main>
      <RouterView />
    </main>
  </div>
</template>
