<template>
  <span class="status-badge" :class="badgeClass">
    {{ value || "Unknown" }}
  </span>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  value: {
    type: String,
    default: ""
  }
});

const badgeClass = computed(() => {
  return (props.value || "unknown")
    .toLowerCase()
    .replace(/\s+/g, "-");
});
</script>