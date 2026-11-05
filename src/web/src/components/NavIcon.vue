<script setup>
// Kenar çubuğu için sade çizgi ikonlar (24x24, stroke). Kütüphane bağımlılığı olmasın diye elle.
defineProps({ name: { type: String, required: true } })
const paths = {
  dashboard: 'M4 13h6V4H4zm10 7h6V11h-6zM4 20h6v-4H4zm10-11h6V4h-6z',
  tickets: 'M4 7h16v4a2 2 0 0 0 0 4v4H4v-4a2 2 0 0 0 0-4zM9 7v12',
  voice: 'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3',
  assistant: 'M4 5h16v11H9l-5 4zM8 10h8M8 13h5',
  approvals: 'M5 12l4 4 10-10M4 20h16',
  warranty: 'M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6zM9 12l2 2 4-4',
  analytics: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  reports: 'M12 3v9l6 3M21 12a9 9 0 1 1-9-9',
  menu: 'M4 6h16M4 12h16M4 18h16',
}
</script>
<template>
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path :d="paths[name]" />
  </svg>
</template>
