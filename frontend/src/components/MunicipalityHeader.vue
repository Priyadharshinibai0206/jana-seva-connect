
<script setup>
defineProps({
  showLogout: {
    type: Boolean,
    default: false
  }
})

defineEmits(['logout'])
</script>

<template>
  <header class="navbar">
    <div class="container navbar-inner">

      <RouterLink to="/municipality/login" class="brand">
        <div class="brand-mark">J</div>

        <div>
          <div class="brand-name">Jana Seva Connect</div>
          <div class="brand-tagline">Municipality Portal</div>
        </div>
      </RouterLink>

      <nav class="nav-links">
        <button
          v-if="showLogout"
          class="nav-button"
          type="button"
          @click="$emit('logout')"
        >
          Logout
        </button>
      </nav>

    </div>
  </header>
</template>

<script>
import { RouterLink } from 'vue-router'
</script>
