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
      <div class="muted">Departman ve işlem bazında çağrı sayısı, maliyet ve gecikme. Kaynak: denetim kaydı (audit log).</div>
    </div>
    <select v-model.number="days" style="width:140px">
      <option :value="1">Son 1 gün</option><option :value="7">Son 7 gün</option><option :value="30">Son 30 gün</option>
    </select>
  </div>
  <ErrorBox :error="error" />
  <template v-if="report">
    <div class="gauges" style="grid-template-columns:repeat(4,minmax(0,1fr))">
      <div class="gauge"><div class="label">Çağrı</div><div class="value">{{ report.calls }}</div></div>
      <div class="gauge"><div class="label">Toplam maliyet</div><div class="value">{{ fmtUsd(report.costUsd) }}</div></div>
      <div class="gauge"><div class="label">Çağrı başına</div><div class="value">{{ fmtUsd(report.calls ? report.costUsd / report.calls : 0) }}</div></div>
      <div class="gauge"><div class="label">p95 gecikme</div><div class="value">{{ (report.p95LatencyMs / 1000).toFixed(1) }} sn</div></div>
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
