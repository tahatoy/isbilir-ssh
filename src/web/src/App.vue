<script setup>
import { computed, onMounted, provide, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api, label } from './api'
import { logout } from './auth'
import NavIcon from './components/NavIcon.vue'

const me = ref(null)
const error = ref('')
const counts = ref({ approvals: 0, warranty: 0 })
const navOpen = ref(false)
const route = useRoute()
provide('me', me)

async function refreshCounts() {
  try {
    const d = await api('/api/dashboard')
    counts.value = { approvals: d.kpis.pendingApprovals, warranty: d.kpis.pendingWarranty }
  } catch { /* panel sayıları kritik değil */ }
}
provide('refreshCounts', refreshCounts)

onMounted(async () => {
  try {
    me.value = await api('/api/me')
    refreshCounts()
  } catch (e) {
    error.value = e.message
  }
})
watch(() => route.path, () => { navOpen.value = false })

const roles = computed(() => me.value?.tokenRoles ?? [])
const has = (...r) => r.some((x) => roles.value.includes(x))

// Menü: rol görmüyorsa öğe hiç çizilmez. Yetkinin asıl kontrolü API'de; burası yalnızca düzen.
const groups = computed(() => [
  { title: 'Operasyon', items: [
    { to: '/dashboard', text: 'Panel', icon: 'dashboard', show: true },
    { to: '/tickets', text: 'Talepler', icon: 'tickets', show: true },
    { to: '/service-report', text: 'Sesli servis raporu', icon: 'voice', show: has('FieldTechnician', 'DealerTechnician', 'SshManager', 'SystemAdmin') },
    { to: '/assistant', text: 'Teşhis asistanı', icon: 'assistant', show: has('FieldTechnician', 'DealerTechnician', 'SshManager', 'SystemAdmin', 'WarrantySpecialist', 'CustomerRep') },
  ] },
  { title: 'Karar ve onay', items: [
    { to: '/approvals', text: 'Onaylar', icon: 'approvals', show: true, count: counts.value.approvals },
    { to: '/warranty', text: 'Garanti', icon: 'warranty', show: has('WarrantySpecialist', 'SshManager', 'SystemAdmin', 'FieldTechnician', 'DealerTechnician'), count: counts.value.warranty },
  ] },
  { title: 'Yönetim', items: [
    { to: '/analytics', text: 'Analiz ve trendler', icon: 'analytics', show: has('SshManager', 'SystemAdmin') },
    { to: '/reports', text: 'AI kullanımı', icon: 'reports', show: has('SshManager', 'SystemAdmin') },
  ] },
].map((g) => ({ ...g, items: g.items.filter((i) => i.show) })).filter((g) => g.items.length))

const initials = computed(() => (me.value?.fullName ?? '?').split(' ').map((p) => p[0]).slice(0, 2).join(''))
</script>

<template>
  <div class="shell">
    <aside class="sidebar" :class="{ open: navOpen }">
      <div class="brand">
        <span class="mark">İ</span>
        <div><strong>İşbilir SSH</strong><small>Anadolu Makina · Satış sonrası</small></div>
      </div>
      <nav v-if="me">
        <div v-for="g in groups" :key="g.title" class="navgroup">
          <span>{{ g.title }}</span>
          <RouterLink v-for="i in g.items" :key="i.to" :to="i.to" class="navlink">
            <NavIcon :name="i.icon" />{{ i.text }}
            <span v-if="i.count" class="count">{{ i.count }}</span>
          </RouterLink>
        </div>
      </nav>
      <div class="foot">Yetki ve onay kararlarını sistem değil, yetkili kişi verir.</div>
    </aside>

    <div class="content">
      <header class="topbar">
        <button class="ghost menu-btn" aria-label="Menüyü aç" @click="navOpen = !navOpen"><NavIcon name="menu" style="width:20px;height:20px" /></button>
        <div class="crumb">{{ route.meta.title ?? '' }}<small>{{ route.meta.subtitle ?? '' }}</small></div>
        <div class="spacer"></div>
        <div class="user" v-if="me">
          <div>
            <strong>{{ me.fullName }}</strong>
            <small>{{ label(me.role) }}<template v-if="me.dealerName"> · {{ me.dealerName }}</template></small>
          </div>
          <span class="avatar">{{ initials }}</span>
          <button class="ghost" @click="logout">Çıkış yap</button>
        </div>
      </header>
      <main>
        <div v-if="error" class="alert">Kullanıcı bilgisi alınamadı: {{ error }}. API çalışıyor mu? (<code>.\start.cmd</code>)</div>
        <RouterView v-else-if="me" />
        <div v-else class="muted pad">Yükleniyor…</div>
      </main>
    </div>
  </div>
</template>
