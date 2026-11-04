<script setup>
import { computed, onMounted, provide, ref } from 'vue'
import { api, label } from './api'
import { logout } from './auth'

const me = ref(null)
const error = ref('')
provide('me', me)

onMounted(async () => {
  try {
    me.value = await api('/api/me')
  } catch (e) {
    error.value = e.message
  }
})

const can = computed(() => {
  const roles = me.value?.tokenRoles ?? []
  const has = (...r) => r.some((x) => roles.includes(x))
  return {
    tickets: true,
    assistant: has('FieldTechnician', 'DealerTechnician', 'SshManager', 'SystemAdmin', 'WarrantySpecialist', 'CustomerRep'),
    approvals: true,
    warranty: has('WarrantySpecialist', 'SshManager', 'SystemAdmin', 'FieldTechnician', 'DealerTechnician'),
    reports: has('SshManager', 'SystemAdmin'),
    serviceReport: has('FieldTechnician', 'DealerTechnician', 'SshManager', 'SystemAdmin'),
  }
})
</script>

<template>
  <div class="shell">
    <header class="topbar">
      <div class="brand">
        <span class="logo">İ</span>
        <div>
          <strong>İşbilir SSH</strong>
          <small>Anadolu Makina · Satış Sonrası</small>
        </div>
      </div>
      <nav>
        <RouterLink to="/tickets">Talepler</RouterLink>
        <RouterLink v-if="can.assistant" to="/assistant">Teşhis asistanı</RouterLink>
        <RouterLink to="/approvals">Onaylar</RouterLink>
        <RouterLink v-if="can.warranty" to="/warranty">Garanti</RouterLink>
        <RouterLink v-if="can.serviceReport" to="/service-report">Sesli rapor</RouterLink>
        <RouterLink v-if="can.reports" to="/analytics">Analiz</RouterLink>
        <RouterLink v-if="can.reports" to="/reports">Rapor</RouterLink>
      </nav>
      <div class="user" v-if="me">
        <div>
          <strong>{{ me.fullName }}</strong>
          <small>{{ label(me.role) }}<template v-if="me.dealerName"> · {{ me.dealerName }}</template></small>
        </div>
        <button class="ghost" @click="logout">Çıkış</button>
      </div>
    </header>
    <main>
      <div v-if="error" class="alert">Kullanıcı bilgisi alınamadı: {{ error }}. API çalışıyor mu?</div>
      <RouterView v-else-if="me" />
      <div v-else class="muted pad">Yükleniyor…</div>
    </main>
  </div>
</template>
