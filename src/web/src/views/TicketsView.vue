<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, fmtDate, fmtUsd, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const router = useRouter()
const filter = reactive({ unclassifiedOnly: true, category: '', page: 1 })
const page = ref({ items: [], total: 0, page: 1, pageSize: 25 })
const selected = ref(null)
const classification = ref(null)
const busy = ref(false)
const error = ref(null)
const showNew = ref(false)
const form = reactive({ customerId: '', channel: 'Email', rawText: '' })

async function load() {
  error.value = null
  try {
    page.value = await api('/api/tickets', { query: { ...filter, pageSize: 25 } })
  } catch (e) { error.value = e.message }
}

async function open(id) {
  classification.value = null
  try { selected.value = await api(`/api/tickets/${id}`) } catch (e) { error.value = e.message }
}

async function classify() {
  busy.value = true; error.value = null
  try {
    classification.value = await api(`/api/tickets/${selected.value.id}/classify`, { method: 'POST' })
    selected.value = await api(`/api/tickets/${selected.value.id}`)
    await load()
  } catch (e) { error.value = e.message } finally { busy.value = false }
}

async function createTicket() {
  busy.value = true; error.value = null
  try {
    const t = await api('/api/tickets', { method: 'POST', body: { customerId: Number(form.customerId), channel: form.channel, rawText: form.rawText, classify: true } })
    showNew.value = false; form.rawText = ''
    filter.unclassifiedOnly = false
    await load(); await open(t.id)
  } catch (e) { error.value = e.message } finally { busy.value = false }
}

function askAssistant() {
  router.push({ path: '/assistant', query: { serial: selected.value.serialNo ?? '', ticket: selected.value.id } })
}

watch(() => [filter.unclassifiedOnly, filter.category], () => { filter.page = 1; load() })
watch(() => filter.page, load)
onMounted(load)
</script>

<template>
  <div class="page-head">
    <div>
      <div class="muted">Gelen talepler LLM ile okunur; öncelik ve ekip şirket kurallarıyla kodda belirlenir.</div>
    </div>
    <div class="row-inline">
      <label class="row-inline"><input type="checkbox" v-model="filter.unclassifiedOnly" style="width:auto"> Yalnızca sınıflandırılmamış</label>
      <select v-model="filter.category" style="width:160px">
        <option value="">Tüm kategoriler</option>
        <option v-for="c in ['Malfunction','Warranty','SparePart','Complaint','Other']" :key="c" :value="c">{{ label(c) }}</option>
      </select>
      <button class="primary" @click="showNew = !showNew">Yeni talep</button>
    </div>
  </div>
  <ErrorBox :error="error" />

  <div v-if="showNew" class="card" style="margin-bottom:12px">
    <h2>Yeni talep</h2>
    <div class="row-inline">
      <label class="field" style="width:160px"><span>Müşteri no</span><input v-model="form.customerId" type="number" min="1"></label>
      <label class="field" style="width:160px"><span>Kanal</span>
        <select v-model="form.channel"><option>Email</option><option>WebForm</option><option>Phone</option><option>Dealer</option></select>
      </label>
    </div>
    <label class="field"><span>Talep metni</span><textarea v-model="form.rawText" rows="3" placeholder="Örn. X-300 presimiz E-204 hatası veriyor, basınç düşük..." /></label>
    <button class="primary" :disabled="busy || !form.customerId || !form.rawText" @click="createTicket">Kaydet ve sınıflandır</button>
  </div>

  <div class="grid2">
    <div class="card">
      <table>
        <thead><tr><th>#</th><th>Tarih</th><th>Müşteri</th><th>Talep</th><th>Kategori</th><th>Öncelik</th></tr></thead>
        <tbody>
          <tr v-for="t in page.items" :key="t.id" class="row" :class="{ active: selected?.id === t.id }" @click="open(t.id)">
            <td>{{ t.id }}</td>
            <td class="muted">{{ fmtDate(t.createdAt) }}</td>
            <td>{{ t.customerTitle }}</td>
            <td><span class="clamp">{{ t.preview }}</span></td>
            <td><span v-if="t.category" class="badge">{{ label(t.category) }}</span><span v-else class="badge warn">Yeni</span></td>
            <td><span v-if="t.priority" class="badge" :class="t.priority">{{ label(t.priority) }}</span></td>
          </tr>
          <tr v-if="!page.items.length"><td colspan="6" class="muted">Talep yok.</td></tr>
        </tbody>
      </table>
      <div class="pager">
        <span class="muted">{{ page.total }} talep</span>
        <button :disabled="filter.page <= 1" @click="filter.page--">‹</button>
        <span>{{ page.page }}</span>
        <button :disabled="page.page * page.pageSize >= page.total" @click="filter.page++">›</button>
      </div>
    </div>

    <div>
      <div v-if="!selected" class="card muted">Ayrıntı için soldan bir talep seçin.</div>
      <template v-else>
        <div class="card">
          <div class="page-head" style="margin-bottom:8px">
            <h2>Talep #{{ selected.id }}</h2>
            <div class="row-inline">
              <button class="primary" :disabled="busy" @click="classify">{{ busy ? 'Sınıflandırılıyor…' : (selected.category ? 'Yeniden sınıflandır' : 'Sınıflandır') }}</button>
              <button @click="askAssistant">Asistana sor</button>
            </div>
          </div>
          <dl class="kv">
            <dt>Müşteri</dt><dd>{{ selected.customerTitle }} ({{ selected.customerCity }}) · {{ selected.dealerName }}</dd>
            <dt>Kanal / tarih</dt><dd>{{ selected.channel }} · {{ fmtDate(selected.createdAt) }}</dd>
            <dt>Makine</dt><dd>{{ selected.serialNo ?? '-' }} <span class="muted" v-if="selected.modelCode">({{ selected.modelCode }})</span></dd>
            <dt>Durum</dt><dd><span class="badge" :class="selected.status">{{ label(selected.status) }}</span></dd>
            <dt>Kategori</dt><dd>{{ label(selected.category) }}</dd>
            <dt>Öncelik</dt><dd><span v-if="selected.priority" class="badge" :class="selected.priority">{{ label(selected.priority) }}</span><span v-else>-</span></dd>
            <dt>Ekip</dt><dd>{{ selected.assignedTeam ?? '-' }}</dd>
          </dl>
          <div class="note" style="margin-top:10px"><pre class="text">{{ selected.rawText }}</pre></div>
        </div>

        <div v-if="classification" class="card">
          <h2>Sınıflandırma sonucu</h2>
          <dl class="kv">
            <dt>Özet</dt><dd>{{ classification.summary }}</dd>
            <dt>Kategori</dt><dd>{{ label(classification.category) }}</dd>
            <dt>Öncelik</dt><dd>{{ label(classification.priority) }} <span class="muted">({{ { error_code_severity: 'hata kodunun önem derecesi', category_rule: 'kategori kuralı', llm_urgency: 'metindeki aciliyet' }[classification.prioritySource] }})</span></dd>
            <dt>Ekip</dt><dd>{{ classification.assignedTeam }}</dd>
            <dt>Hata kodu</dt><dd>{{ classification.errorCode ?? '-' }}</dd>
            <dt>Seri no</dt><dd>{{ classification.serialNo ?? '-' }} <span class="muted" v-if="classification.serialSource">({{ { text: 'metinden', customer_fleet: 'müşterinin filosundan', ticket: 'talepte kayıtlı' }[classification.serialSource] }})</span></dd>
            <dt>Model / maliyet</dt><dd class="muted">{{ classification.model }} · {{ classification.inputTokens }}+{{ classification.outputTokens }} token · {{ fmtUsd(classification.costUsd) }} · {{ classification.latencyMs }} ms</dd>
          </dl>
          <ul v-if="classification.notes.length" class="muted" style="margin:8px 0 0">
            <li v-for="n in classification.notes" :key="n">{{ n }}</li>
          </ul>
        </div>

        <div v-if="selected.serviceRecords.length" class="card">
          <h2>Servis kayıtları</h2>
          <table>
            <tr v-for="r in selected.serviceRecords" :key="r.id"><td>#{{ r.id }}</td><td>{{ fmtDate(r.createdAt) }}</td><td>{{ r.errorCode }}</td><td>{{ r.diagnosis ?? 'Açık' }}</td></tr>
          </table>
        </div>
      </template>
    </div>
  </div>
</template>
