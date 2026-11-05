<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { api, fmtDate, fmtUsd, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const me = inject('me')
const d = ref(null)
const alerts = ref([])
const error = ref(null)
const isManager = computed(() => (me.value?.tokenRoles ?? []).some((r) => ['SshManager', 'SystemAdmin'].includes(r)))

onMounted(async () => {
  try { d.value = await api('/api/dashboard') } catch (e) { error.value = e.message }
  if (isManager.value) {
    try { alerts.value = (await api('/api/analytics/trends', { query: { months: 8 } })).alerts ?? [] } catch { /* AI servisi kapalıysa panel yine açılır */ }
  }
})

const maxDay = computed(() => Math.max(1, ...(d.value?.ticketsPerDay ?? []).map((x) => x.count)))
const maxCat = computed(() => Math.max(1, ...(d.value?.openByCategory ?? []).map((x) => x.count)))
const maxCode = computed(() => Math.max(1, ...(d.value?.topErrorCodes ?? []).map((x) => x.count)))
const isWeekend = (day) => [0, 6].includes(new Date(day).getDay())
const dayLabel = (day) => new Date(day).toLocaleDateString('tr-TR', { day: 'numeric', month: 'short' })
const pct = (v) => (v === null || v === undefined ? '-' : `%${Math.round(v * 100)}`)
const greeting = computed(() => {
  const h = new Date().getHours()
  return h < 12 ? 'Günaydın' : h < 18 ? 'İyi çalışmalar' : 'İyi akşamlar'
})
</script>

<template>
  <ErrorBox :error="error" />
  <template v-if="d">
    <p class="muted" style="margin:0 0 14px">{{ greeting }}, {{ me.fullName.split(' ')[0] }}. Bugün {{ d.kpis.openTickets }} açık talep var,
      bunların {{ d.kpis.urgentOpen }} tanesi yüksek ya da acil öncelikli.</p>

    <section class="gauges" aria-label="Özet göstergeler">
      <RouterLink to="/tickets" class="gauge">
        <div class="label">Açık talep</div><div class="value">{{ d.kpis.openTickets }}</div>
        <div class="sub">son 7 günde {{ d.kpis.newLast7Days }} yeni</div>
      </RouterLink>
      <RouterLink to="/tickets" class="gauge" :class="{ hot: d.kpis.urgentOpen > 0 }">
        <div class="label">Yüksek / acil</div><div class="value">{{ d.kpis.urgentOpen }}</div>
        <div class="sub">öncelikli müdahale</div>
      </RouterLink>
      <RouterLink to="/tickets" class="gauge">
        <div class="label">Sınıflandırılmamış</div><div class="value">{{ d.kpis.unclassified }}</div>
        <div class="sub">AI ya da elle</div>
      </RouterLink>
      <RouterLink to="/approvals" class="gauge">
        <div class="label">Onay bekleyen</div><div class="value">{{ d.kpis.pendingApprovals }}</div>
        <div class="sub">sipariş ve yanıt</div>
      </RouterLink>
      <RouterLink to="/warranty" class="gauge">
        <div class="label">Garanti kararı</div><div class="value">{{ d.kpis.pendingWarranty }}</div>
        <div class="sub">karar bekliyor</div>
      </RouterLink>
      <div class="gauge">
        <div class="label">İlk seferde çözüm</div><div class="value">{{ pct(d.kpis.firstTimeFixRate) }}</div>
        <div class="sub">30 gün · ort. {{ d.kpis.avgDurationMin ?? '-' }} dk · {{ d.kpis.serviceRecords30d }} kayıt</div>
      </div>
    </section>

    <div v-for="a in alerts.slice(0, 2)" :key="a.production_batch + a.diagnosis" class="hazard" role="alert">
      <div class="stripe"></div>
      <div class="body">
        <strong>Saha uyarısı: {{ a.model_code }} · {{ a.production_batch }} partisinde "{{ a.diagnosis }}" artıyor</strong>
        <span class="muted">Diğer partilere göre {{ a.lift }} kat, {{ a.onset_month }} itibarıyla. Son 8 ayda {{ a.recent_failures }} arıza, {{ a.machines_in_batch }} makine.</span>
      </div>
      <div class="act"><RouterLink to="/analytics"><button>Analizde incele</button></RouterLink></div>
    </div>

    <div class="grid2" style="margin-bottom:16px">
      <section class="card">
        <div class="card-head"><h2>Gelen talepler</h2><span class="muted">son 30 gün · {{ d.ticketsPerDay.reduce((s, x) => s + x.count, 0) }} talep</span></div>
        <div class="bars" role="img" :aria-label="'Son 30 günde günlük talep sayısı'">
          <div v-for="x in d.ticketsPerDay" :key="x.day" class="bar" :class="{ weekend: isWeekend(x.day) }"
               :style="{ height: (x.count / maxDay * 100) + '%' }" :title="`${dayLabel(x.day)}: ${x.count} talep`"></div>
        </div>
        <div class="axis"><span>{{ dayLabel(d.ticketsPerDay[0].day) }}</span><span>açık mavi: hafta sonu</span><span>{{ dayLabel(d.ticketsPerDay.at(-1).day) }}</span></div>
      </section>
      <section class="card">
        <div class="card-head"><h2>Açık talepler, kategoriye göre</h2></div>
        <div v-for="c in d.openByCategory" :key="c.name" class="hbar">
          <span>{{ c.name === 'Unclassified' ? 'Sınıflandırılmamış' : label(c.name) }}</span>
          <div class="track"><div class="fill" :style="{ width: (c.count / maxCat * 100) + '%' }"></div></div>
          <span class="n">{{ c.count }}</span>
        </div>
        <div v-if="!d.openByCategory.length" class="empty">Açık talep yok.</div>
      </section>
    </div>

    <div class="grid3">
      <section class="card">
        <div class="card-head"><h2>Öncelikli açık talepler</h2><RouterLink to="/tickets">Tümü</RouterLink></div>
        <div v-for="t in d.recentTickets" :key="t.id" class="list-item">
          <div class="main">
            <div class="t">#{{ t.id }} · {{ t.customerTitle }}</div>
            <div class="d">{{ t.serialNo ?? 'seri no yok' }} · {{ t.preview }}</div>
          </div>
          <span v-if="t.priority" class="badge" :class="t.priority">{{ label(t.priority) }}</span>
        </div>
        <div v-if="!d.recentTickets.length" class="empty">Açık talep yok.</div>
      </section>
      <section class="card">
        <div class="card-head"><h2>Onay bekleyenler</h2><RouterLink to="/approvals">Onaylara git</RouterLink></div>
        <div v-for="a in d.pendingApprovals" :key="a.id" class="list-item">
          <div class="main"><div class="t">{{ a.summary }}</div><div class="d">{{ label(a.type) }} · {{ fmtDate(a.createdAt) }}</div></div>
        </div>
        <div v-if="!d.pendingApprovals.length" class="empty">Bekleyen onay yok.</div>
      </section>
      <section class="card">
        <div class="card-head"><h2>En sık hata kodları</h2><span class="muted">son 90 gün</span></div>
        <div v-for="c in d.topErrorCodes" :key="c.name" class="hbar" style="grid-template-columns:64px 1fr 40px">
          <strong>{{ c.name }}</strong>
          <div class="track"><div class="fill" :style="{ width: (c.count / maxCode * 100) + '%', background: 'var(--graphite-2)' }"></div></div>
          <span class="n">{{ c.count }}</span>
        </div>
        <div v-if="!d.topErrorCodes.length" class="empty">Kayıt yok.</div>
        <p v-if="d.kpis.aiCostUsd30d !== null" class="muted" style="margin:12px 0 0;font-size:13px">
          AI kullanımı (30 gün): {{ d.kpis.aiCalls30d }} çağrı, {{ fmtUsd(d.kpis.aiCostUsd30d) }}.
          <RouterLink to="/reports">Ayrıntı</RouterLink>
        </p>
      </section>
    </div>
  </template>
  <div v-else-if="!error" class="muted">Panel yükleniyor…</div>
</template>
