<script setup>
import { inject, onMounted, ref, watch } from 'vue'
import { api, fmtDate, fmtUsd, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const me = inject('me')
const pendingOnly = ref(true)
const items = ref([])
const selected = ref(null)
const assessment = ref(null)
const busy = ref(false)
const error = ref(null)
const isSpecialist = () => me.value?.tokenRoles?.includes('WarrantySpecialist')
const canAssess = () => ['WarrantySpecialist', 'SshManager', 'SystemAdmin'].some((r) => me.value?.tokenRoles?.includes(r))
const ruleLabel = { sale_date: 'Satış tarihi', warranty_period: 'Garanti süresi', service_record: 'Servis kaydı' }

async function load() {
  error.value = null
  try { items.value = await api('/api/warranty-claims', { query: { pendingOnly: pendingOnly.value, take: 100 } }) } catch (e) { error.value = e.message }
}
async function open(id) {
  assessment.value = null
  try { selected.value = await api(`/api/warranty-claims/${id}`) } catch (e) { error.value = e.message }
}
async function assess() {
  busy.value = true; error.value = null
  try {
    assessment.value = await api(`/api/warranty-claims/${selected.value.id}/assess`, { method: 'POST' })
    selected.value = await api(`/api/warranty-claims/${selected.value.id}`)
    await load()
  } catch (e) { error.value = e.message } finally { busy.value = false }
}
async function decide(decision) {
  busy.value = true; error.value = null
  try {
    selected.value = await api(`/api/warranty-claims/${selected.value.id}/decision`, { method: 'POST', body: { decision } })
    await load()
  } catch (e) { error.value = e.message } finally { busy.value = false }
}

watch(pendingOnly, load)
onMounted(load)
</script>

<template>
  <div class="page-head">
    <div>
      <h1>Garanti talepleri</h1>
      <div class="muted">Kesin kurallar kodda kontrol edilir; yoruma açık istisnaları (yanlış kullanım, sarf malzemesi) AI değerlendirir. Kararı garanti uzmanı verir.</div>
    </div>
    <label class="row-inline"><input type="checkbox" v-model="pendingOnly" style="width:auto"> Yalnızca karar bekleyenler</label>
  </div>
  <ErrorBox :error="error" />
  <div class="grid2">
    <div class="card">
      <table>
        <thead><tr><th>#</th><th>Makine</th><th>Müşteri</th><th>Teşhis</th><th>AI</th><th>Karar</th></tr></thead>
        <tbody>
          <tr v-for="c in items" :key="c.id" class="row" :class="{ active: selected?.id === c.id }" @click="open(c.id)">
            <td>{{ c.id }}</td><td>{{ c.serialNo }}</td><td>{{ c.customerTitle }}</td>
            <td>{{ c.errorCode }} {{ c.diagnosis }}</td>
            <td><span v-if="c.aiSuggestion" class="badge" :class="c.aiSuggestion">{{ label(c.aiSuggestion) }}</span></td>
            <td><span v-if="c.decision" class="badge" :class="c.decision">{{ label(c.decision) }}</span></td>
          </tr>
          <tr v-if="!items.length"><td colspan="6" class="muted">Kayıt yok.</td></tr>
        </tbody>
      </table>
    </div>
    <div>
      <div v-if="!selected" class="card muted">Ayrıntı için bir talep seçin.</div>
      <template v-else>
        <div class="card">
          <div class="page-head" style="margin-bottom:8px">
            <h2>Garanti talebi #{{ selected.id }}</h2>
            <button v-if="canAssess()" class="primary" :disabled="busy" @click="assess">{{ busy ? 'Değerlendiriliyor…' : 'AI ön değerlendirme' }}</button>
          </div>
          <dl class="kv">
            <dt>Makine</dt><dd>{{ selected.serialNo }} · {{ selected.modelName }}</dd>
            <dt>Müşteri</dt><dd>{{ selected.customerTitle }}</dd>
            <dt>Satış / garanti bitiş</dt><dd>{{ selected.soldAt }} / {{ selected.warrantyEndsAt }}</dd>
            <dt>Servis tarihi</dt><dd>{{ fmtDate(selected.serviceDate) }} (kayıt #{{ selected.serviceRecordId }})</dd>
            <dt>Belirti</dt><dd>{{ selected.symptom }}</dd>
            <dt>Teşhis</dt><dd>{{ selected.diagnosis ?? '-' }}</dd>
            <dt>Yapılan işlem</dt><dd>{{ selected.actionTaken ?? '-' }}</dd>
            <dt>Parçalar</dt><dd>{{ selected.parts.join(', ') || '-' }}</dd>
          </dl>
        </div>
        <div class="card">
          <h2>1. katman: kesin kurallar</h2>
          <div v-for="r in selected.rules" :key="r.rule" class="rule">
            <span class="badge" :class="r.passed ? 'ok' : 'bad'">{{ r.passed ? 'Geçti' : 'Kaldı' }}</span>
            <span><strong>{{ ruleLabel[r.rule] ?? r.rule }}:</strong> {{ r.detail }}</span>
          </div>
        </div>
        <div class="card" v-if="selected.aiSuggestion || assessment">
          <h2>2. katman: AI önerisi <span class="badge" :class="(assessment ?? selected).aiSuggestion ?? assessment?.suggestion">{{ label(assessment?.suggestion ?? selected.aiSuggestion) }}</span></h2>
          <p>{{ assessment?.reasoning ?? selected.aiReasoning }}</p>
          <template v-if="assessment">
            <div v-if="assessment.misuseIndicators.length"><strong>Kapsam dışı belirtiler:</strong> {{ assessment.misuseIndicators.join('; ') }}</div>
            <div class="muted" v-if="assessment.citations.length">Kaynak: {{ assessment.citations.join(' · ') }}</div>
            <div class="muted">Katman: {{ assessment.layer === 'rules' ? 'kesin kural (LLM çağrılmadı)' : 'LLM' }} · {{ fmtUsd(assessment.costUsd) }}</div>
          </template>
        </div>
        <div class="card">
          <h2>Uzman kararı</h2>
          <div v-if="selected.decision">
            <span class="badge" :class="selected.decision">{{ label(selected.decision) }}</span>
            <span class="muted"> {{ selected.decidedByName }} · {{ fmtDate(selected.decidedAt) }}</span>
          </div>
          <div v-else-if="isSpecialist()" class="row-inline">
            <button class="ok" :disabled="busy" @click="decide('Approved')">Garanti kapsamında</button>
            <button class="bad" :disabled="busy" @click="decide('Rejected')">Reddet</button>
          </div>
          <div v-else class="muted">Kararı garanti uzmanı verir.</div>
        </div>
      </template>
    </div>
  </div>
</template>
