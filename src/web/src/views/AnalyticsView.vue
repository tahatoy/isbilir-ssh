<script setup>
import { onMounted, ref } from 'vue'
import { api, fmtUsd } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const examples = [
  'X-300 hidrolik pompa arızaları hangi partide arttı?',
  'E-204 hata kodunda en sık değişen parça hangisi?',
  'Son 6 ayda bölgelere göre servis kaydı sayısı',
  'İlk seferde çözüm oranı en düşük model hangisi?',
]
const question = ref(examples[0])
const result = ref(null)
const busy = ref(false)
const error = ref(null)
const showSql = ref(false)
const trends = ref(null)
const clusters = ref(null)
const clusterBusy = ref(false)

async function askQ() {
  error.value = null; busy.value = true; result.value = null
  try { result.value = await api('/api/analytics/ask', { method: 'POST', body: { question: question.value } }) }
  catch (e) { error.value = e.message } finally { busy.value = false }
}
async function loadClusters() {
  clusterBusy.value = true
  try { clusters.value = await api('/api/analytics/clusters') } catch (e) { error.value = e.message } finally { clusterBusy.value = false }
}
onMounted(async () => {
  try { trends.value = await api('/api/analytics/trends', { query: { months: 8 } }) } catch (e) { error.value = e.message }
})
</script>

<template>
  <div class="page-head">
    <div>
      <div class="muted">Doğal dilde soru sorun; AI yalnızca okuma yetkili view'lar üzerinde SQL yazar, sorgu çalıştırılmadan önce doğrulanır.</div>
    </div>
  </div>
  <ErrorBox :error="error" />

  <template v-if="trends">
    <div v-if="!trends.alerts?.length" class="card muted" style="margin-bottom:16px">Son 8 ayda anormal arıza artışı yok.</div>
    <div v-for="a in trends.alerts" :key="a.production_batch + a.diagnosis" class="hazard" role="alert">
      <div class="stripe"></div>
      <div class="body">
        <strong>{{ a.model_code }} · {{ a.production_batch }}: {{ a.diagnosis }}</strong>
        <span>{{ a.message }}</span>
        <div class="muted" style="font-size:12px;margin-top:4px">Diğer partilere göre {{ a.lift }} kat · z {{ a.z_score }} · başlangıç {{ a.onset_month ?? '-' }}</div>
      </div>
      <div class="act">
        <div class="bars" style="height:44px;width:150px;gap:2px" :title="'Aylık arıza sayısı'">
          <div v-for="[k, v] in Object.entries(a.monthly).sort()" :key="k" class="bar" :style="{ height: (v / Math.max(1, ...Object.values(a.monthly)) * 100) + '%', background: 'var(--graphite-2)' }" :title="`${k}: ${v}`"></div>
        </div>
      </div>
    </div>
  </template>

  <div class="card">
    <h2>Soru sor</h2>
    <div class="row-inline">
      <input v-model="question" @keyup.enter="askQ" />
      <button class="primary" :disabled="busy || question.trim().length < 3" @click="askQ">{{ busy ? 'Çalışıyor…' : 'Sor' }}</button>
    </div>
    <div class="row-inline" style="flex-wrap:wrap;margin-top:8px">
      <button v-for="e in examples" :key="e" class="ghost" style="font-size:12px" @click="question = e; askQ()">{{ e }}</button>
    </div>
    <template v-if="result">
      <div v-if="result.error" class="alert" style="margin-top:12px">{{ result.answer }}</div>
      <p v-else style="margin-top:12px;white-space:pre-wrap"><strong>{{ result.answer }}</strong></p>
      <div class="muted" style="font-size:12px">{{ result.rowCount }} satır · {{ result.attempts }} deneme · {{ fmtUsd(result.usage.costUsd) }} · {{ (result.latencyMs / 1000).toFixed(1) }} sn
        · <a href="#" @click.prevent="showSql = !showSql">{{ showSql ? 'SQL gizle' : 'SQL göster' }}</a></div>
      <pre v-if="showSql && result.sql" style="background:#f6f7f9;padding:10px;border-radius:6px;overflow:auto;font-size:12px">{{ result.sql }}</pre>
      <div v-if="result.explanation && showSql" class="muted">{{ result.explanation }}</div>
      <table v-if="result.rows.length" style="margin-top:10px">
        <thead><tr><th v-for="c in result.columns" :key="c">{{ c }}</th></tr></thead>
        <tbody><tr v-for="(r, i) in result.rows.slice(0, 50)" :key="i"><td v-for="(v, j) in r" :key="j">{{ v }}</td></tr></tbody>
      </table>
    </template>
  </div>

  <div class="card">
    <div class="row-inline"><h2 style="margin:0">Arıza nedeni kümeleri</h2>
      <button style="margin-left:auto" :disabled="clusterBusy" @click="loadClusters">{{ clusterBusy ? 'Kümeleniyor…' : 'Kümele (son 12 ay)' }}</button></div>
    <div class="muted" style="font-size:12px">Teknisyenlerin farklı yazdığı teşhisler anlam benzerliğiyle gruplanır.</div>
    <table v-if="clusters" style="margin-top:8px">
      <thead><tr><th>Küme</th><th>Kayıt</th><th>Modeller</th><th>Örnek yazımlar</th></tr></thead>
      <tbody>
        <tr v-for="c in clusters.clusters" :key="c.label">
          <td>{{ c.label }}</td><td>{{ c.total }}</td>
          <td>{{ Object.entries(c.models).map(([k, v]) => `${k} (${v})`).join(', ') }}</td>
          <td class="muted">{{ c.members.slice(0, 4).map((m) => `${m.diagnosis} (${m.count})`).join(' · ') }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
