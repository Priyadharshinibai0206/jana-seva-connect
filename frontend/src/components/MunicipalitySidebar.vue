
<script setup>
import { RouterLink } from 'vue-router'

defineProps({
  username: {
    type: String,
    default: 'municipality'
  }
})

defineEmits(['departmentsClick'])
</script>

<template>
  <aside class="sidebar">

    <div class="brand">
      Jana Seva Connect
      <small>Municipality workspace</small>
    </div>

    <nav class="municipality-sidebar-links">

      <RouterLink
        to="/municipality/dashboard"
        class="nav"
        active-class="active"
      >
        <span>▦</span>
        Overview
      </RouterLink>

      <RouterLink
        to="/municipality/departments"
        class="nav"
        active-class="active"
        @click="$emit('departmentsClick')"
      >
        <span>▤</span>
        Departments
      </RouterLink>

      <RouterLink
        to="/municipality/complaints"
        class="nav"
        active-class="active"
      >
        <span>☷</span>
        All Complaints
      </RouterLink>

      <RouterLink
        to="/municipality/reports"
        class="nav"
        active-class="active"
      >
        <span>▧</span>
        AI Summary Reports
      </RouterLink>

    </nav>

    <div class="foot">
      <small>Signed in as</small>
      <strong>{{ username }}</strong>
    </div>

  </aside>
</template>
