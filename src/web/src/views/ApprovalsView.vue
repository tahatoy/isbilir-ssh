<script setup>
import { onMounted, ref, watch } from 'vue'
import { api, fmtDate, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const status = ref('Pending')
const items = ref([])
const selected = ref(null)
const note = ref('')
const busy = ref(false)
const error = ref(null)

async function load() {
  error.value = null
  try { items.value = await api('/api/approvals', { query: { status: status.value } }) } catch (e) { error.value = e.message }
}

async function decide(approve) {
  busy.value = true; error.value = null
  try {
    selected.value = await api(`/api/approvals/${selected.value.id}/decision`, { method: 'POST', body: { approve, note: note.value || null } })
    note.value = ''
    await load()
  } catch (e) { error.value = e.message } finally { busy.value = false }
}

watch(status, load)
onMounted(load)
</script>

<template>
  <div class="page-head">
    <div>
      <h1>Onaylar</h1>
      <div class="muted">Agent'ın ve kullanıcıların açtığı işlem talepleri. İşlem ancak yetkili onayıyla gerçekleşir; kimse kendi talebini onaylayamaz.</div>
    </div>
    <select v-model="status" style="width:180px">
      <option value="Pending">Bekleyenler</option><option value="Approved">Onaylananlar</option>
      <option value="Rejected">Reddedilenler</option><option value="">Tümü</option>
    </select>
  </div>
  <ErrorBox :error="error" />
  <div class="grid2">
    <div class="card">
      <table>
        <thead><tr><th>#</th><th>Tür</th><th>Özet</th><th>Talep eden</th><th>Durum</th></tr></thead>
        <tbody>
          <tr v-for="a in items" :key="a.id" class="row" :class="{ active: selected?.id === a.id }" @click="selected = a">
            <td>{{ a.id }}</td>
            <td>{{ label(a.type) }}</td>
            <td>{{ a.summary }}</td>
            <td>{{ a.requestedByName }} <span v-if="a.requestedVia === 'Agent'" class="badge info">AI</span></td>
            <td><span class="badge" :class="a.status">{{ label(a.status) }}</span></td>
          </tr>
          <tr v-if="!items.length"><td colspan="5" class="muted">Kayıt yok.</td></tr>
        </tbody>
      </table>
    </div>
    <div>
      <div v-if="!selected" class="card muted">Ayrıntı için bir talep seçin.</div>
      <div v-else class="card">
        <h2>#{{ selected.id }} · {{ label(selected.type) }}</h2>
        <dl class="kv">
          <dt>Özet</dt><dd>{{ selected.summary }}</dd>
          <dt>Talep eden</dt><dd>{{ selected.requestedByName }} ({{ selected.requestedVia === 'Agent' ? 'teşhis asistanı aracılığıyla' : 'elle' }}) · {{ fmtDate(selected.createdAt) }}</dd>
          <dt>Durum</dt><dd><span class="badge" :class="selected.status">{{ label(selected.status) }}</span></dd>
          <template v-if="selected.decidedByName">
            <dt>Karar veren</dt><dd>{{ selected.decidedByName }} · {{ fmtDate(selected.decidedAt) }}</dd>
            <dt>Not</dt><dd>{{ selected.decisionNote ?? '-' }}</dd>
          </template>
        </dl>
        <div class="note" style="margin-top:10px">
          <template v-if="selected.type === 'PartOrder'">
            <strong>{{ selected.payload.serialNo }}</strong>
            <ul style="margin:6px 0"><li v-for="i in selected.payload.items" :key="i.partNo">{{ i.qty }} × {{ i.partNo }}</li></ul>
            <div class="muted">Gerekçe: {{ selected.payload.reason || '-' }}</div>
          </template>
          <pre v-else class="text">{{ selected.payload.message }}</pre>
        </div>
        <template v-if="selected.canDecide">
          <label class="field"><span>Not (ret için zorunlu)</span><textarea v-model="note" rows="2" /></label>
          <div class="row-inline">
            <button class="ok" :disabled="busy" @click="decide(true)">Onayla</button>
            <button class="bad" :disabled="busy || !note.trim()" @click="decide(false)">Reddet</button>
          </div>
        </template>
        <p v-else-if="selected.status === 'Pending'" class="muted">Bu talep için karar yetkiniz yok ya da talebi siz açtınız (dört göz ilkesi).</p>
      </div>
    </div>
  </div>
</template>
