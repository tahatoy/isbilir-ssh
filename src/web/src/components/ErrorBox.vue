<script setup>
defineProps({ error: { type: [String, null], default: null } })
</script>
<template>
  <div v-if="error" class="alert">{{ error }}</div>
</template>
