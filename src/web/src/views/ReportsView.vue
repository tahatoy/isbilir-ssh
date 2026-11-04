<script setup>
import { onMounted, ref, watch } from 'vue'
import { api, fmtUsd } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const days = ref(30)
const report = ref(null)
const error = ref(null)
const actionLabel = {
  'assistant.chat': 'Teşhis asistanı', 'ticket.classify': 'Talep sınıflandırma',
  'ticket.classify_preview': 'Sınıflandırma önizleme', 'warranty.assess': 'Garanti ön değerlendirme',
}

async function load() {
  error.value = null
  try { report.value = await api('/api/reports/ai-usage', { query: { days: days.value } }) } catch (e) { error.value = e.message }
}
watch(days, load)
onMounted(load)
</script>

<template>
  <div class="page-head">
    <div>
      <h1>AI kullanım raporu</h1>
      <div class="muted">Departman ve işlem bazında çağrı sayısı, maliyet ve gecikme. Kaynak: denetim kaydı (audit log).</div>
    </div>
    <select v-model.number="days" style="width:140px">
      <option :value="1">Son 1 gün</option><option :value="7">Son 7 gün</option><option :value="30">Son 30 gün</option>
    </select>
  </div>
  <ErrorBox :error="error" />
  <template v-if="report">
    <div class="row-inline" style="gap:12px;margin-bottom:12px">
      <div class="card" style="flex:1"><div class="muted">Çağrı</div><h1>{{ report.calls }}</h1></div>
      <div class="card" style="flex:1"><div class="muted">Toplam maliyet</div><h1>{{ fmtUsd(report.costUsd) }}</h1></div>
      <div class="card" style="flex:1"><div class="muted">Çağrı başı</div><h1>{{ fmtUsd(report.calls ? report.costUsd / report.calls : 0) }}</h1></div>
      <div class="card" style="flex:1"><div class="muted">p95 gecikme</div><h1>{{ (report.p95LatencyMs / 1000).toFixed(1) }} sn</h1></div>
    </div>
    <div class="card">
      <table>
        <thead><tr><th>Departman</th><th>İşlem</th><th>Çağrı</th><th>Maliyet</th><th>Çağrı başı</th><th>Token (girdi / çıktı)</th><th>p50</th><th>p95</th></tr></thead>
        <tbody>
          <tr v-for="r in report.rows" :key="r.department + r.action">
            <td>{{ r.department }}</td><td>{{ actionLabel[r.action] ?? r.action }}</td><td>{{ r.calls }}</td>
            <td>{{ fmtUsd(r.costUsd) }}</td><td>{{ fmtUsd(r.costPerCallUsd) }}</td>
            <td class="muted">{{ r.inputTokens.toLocaleString('tr-TR') }} / {{ r.outputTokens.toLocaleString('tr-TR') }}</td>
            <td>{{ r.p50LatencyMs }} ms</td><td>{{ r.p95LatencyMs }} ms</td>
          </tr>
          <tr v-if="!report.rows.length"><td colspan="8" class="muted">Bu dönemde kayıt yok.</td></tr>
        </tbody>
      </table>
      <p class="muted" style="margin-top:10px">Ayrıntılı izler (her LLM çağrısı ve araç adımı) Langfuse'ta: http://localhost:3000</p>
    </div>
  </template>
</template>
