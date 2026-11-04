<script setup>
import { onMounted, ref } from 'vue'
import { api, apiForm, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'

const tickets = ref([])
const ticketId = ref(null)
const transcript = ref('')
const recording = ref(false)
const audioBlob = ref(null)
const audioUrl = ref(null)
const busy = ref(false)
const error = ref(null)
const draft = ref(null)
const form = ref(null)
const savedId = ref(null)
let recorder = null

onMounted(async () => {
  try {
    const page = await api('/api/tickets', { query: { pageSize: 50 } })
    tickets.value = (page.items ?? page).filter((t) => !['Closed'].includes(t.status) && t.serialNo)
  } catch (e) { error.value = e.message }
})

async function toggleRecord() {
  error.value = null
  if (recording.value) { recorder.stop(); return }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const chunks = []
    recorder = new MediaRecorder(stream)
    recorder.ondataavailable = (e) => chunks.push(e.data)
    recorder.onstop = () => {
      stream.getTracks().forEach((t) => t.stop())
      audioBlob.value = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' })
      audioUrl.value = URL.createObjectURL(audioBlob.value)
      recording.value = false
    }
    recorder.start()
    recording.value = true
  } catch (e) { error.value = 'Mikrofona erişilemedi: ' + e.message }
}

function pickFile(e) {
  const f = e.target.files?.[0]
  if (!f) return
  audioBlob.value = f
  audioUrl.value = URL.createObjectURL(f)
}

async function makeDraft() {
  error.value = null; draft.value = null; savedId.value = null; busy.value = true
  try {
    const fd = new FormData()
    fd.append('ticketId', ticketId.value)
    if (audioBlob.value) fd.append('audio', audioBlob.value, 'kayit.webm')
    else fd.append('transcript', transcript.value)
    const d = await apiForm('/api/service-reports/draft', fd)
    draft.value = d
    form.value = {
      serialNo: d.serialNo ?? '', errorCode: d.form.errorCode ?? '', symptom: d.form.symptom ?? '',
      diagnosis: d.form.diagnosis ?? '', actionTaken: d.form.actionTaken ?? '',
      durationMin: d.form.durationMin, firstTimeFix: d.form.firstTimeFix ?? true,
      parts: d.parts.map((p) => ({ partNo: p.partNo ?? '', name: p.name, qty: p.qty || 1, note: p.note, compatible: p.compatible })),
    }
  } catch (e) { error.value = e.message } finally { busy.value = false }
}

async function submit() {
  error.value = null; busy.value = true
  try {
    const f = form.value
    const r = await api('/api/service-reports', {
      method: 'POST',
      body: {
        ticketId: ticketId.value, serialNo: f.serialNo, errorCode: f.errorCode || null, symptom: f.symptom,
        diagnosis: f.diagnosis, actionTaken: f.actionTaken, durationMin: f.durationMin || null, firstTimeFix: f.firstTimeFix,
        parts: f.parts.filter((p) => p.partNo).map((p) => ({ partNo: p.partNo, qty: Number(p.qty) })),
      },
    })
    savedId.value = r.serviceRecordId
  } catch (e) { error.value = e.message } finally { busy.value = false }
}
</script>

<template>
  <div class="page-head">
    <div>
      <h1>Sesli servis raporu</h1>
      <div class="muted">Sahada sesli not bırakın; AI formu doldurur, siz kontrol edip onaylarsınız. Onaysız hiçbir şey kaydedilmez.</div>
    </div>
  </div>
  <ErrorBox :error="error" />
  <div class="grid2">
    <div class="card">
      <h2>1. Kayıt</h2>
      <label class="field"><span>Talep</span>
        <select v-model="ticketId">
          <option :value="null" disabled>Talep seçin</option>
          <option v-for="t in tickets" :key="t.id" :value="t.id">#{{ t.id }} · {{ t.serialNo }} · {{ label(t.status) }} · {{ (t.preview ?? '').slice(0, 50) }}</option>
        </select>
      </label>
      <div class="row-inline" style="margin-bottom:10px">
        <button :class="recording ? 'bad' : 'primary'" @click="toggleRecord">{{ recording ? '■ Kaydı durdur' : '● Ses kaydet' }}</button>
        <span class="muted">ya da</span>
        <input type="file" accept="audio/*" @change="pickFile" style="width:auto" />
      </div>
      <audio v-if="audioUrl" :src="audioUrl" controls style="width:100%;margin-bottom:10px"></audio>
      <label class="field" v-if="!audioBlob"><span>…ya da notu yazın</span>
        <textarea v-model="transcript" rows="5" placeholder="Örn: X300-2025-000123'teyim, E-204 vardı, pompa contası aşınmış, contayı değiştirdim, 90 dakika sürdü."></textarea>
      </label>
      <div class="row-inline">
        <button class="primary" :disabled="busy || !ticketId || (!audioBlob && transcript.trim().length < 10)" @click="makeDraft">
          {{ busy && !draft ? 'Hazırlanıyor…' : 'Form taslağı oluştur' }}
        </button>
        <button v-if="audioBlob" class="ghost" @click="audioBlob = null; audioUrl = null">Sesi kaldır</button>
      </div>
      <template v-if="draft">
        <h2 style="margin-top:16px">Yazıya dökülen not</h2>
        <p style="white-space:pre-wrap">{{ draft.transcript }}</p>
        <div class="muted">STT: {{ draft.sttProvider }} · maliyet ${{ draft.costUsd.toFixed(4) }} · {{ (draft.latencyMs / 1000).toFixed(1) }} sn</div>
      </template>
    </div>

    <div class="card" v-if="form">
      <h2>2. Kontrol et ve onayla</h2>
      <div v-for="n in draft.notes" :key="n" class="alert" style="background:#fef3e2;color:var(--warn)">{{ n }}</div>
      <div class="row-inline">
        <label class="field" style="flex:1"><span>Seri no</span><input v-model="form.serialNo" /></label>
        <label class="field" style="width:120px"><span>Hata kodu</span><input v-model="form.errorCode" /></label>
        <label class="field" style="width:110px"><span>Süre (dk)</span><input v-model.number="form.durationMin" type="number" /></label>
      </div>
      <label class="field"><span>Belirti</span><textarea v-model="form.symptom" rows="2" /></label>
      <label class="field"><span>Teşhis (kök neden)</span><input v-model="form.diagnosis" /></label>
      <label class="field"><span>Yapılan işlem</span><textarea v-model="form.actionTaken" rows="2" /></label>
      <h2>Parçalar</h2>
      <table>
        <thead><tr><th>Parça no</th><th>Ad</th><th>Adet</th><th></th></tr></thead>
        <tbody>
          <tr v-for="(p, i) in form.parts" :key="i">
            <td><input v-model="p.partNo" style="width:110px" /></td>
            <td>{{ p.name }}<div v-if="p.note" class="muted" style="font-size:12px">{{ p.note }}</div></td>
            <td><input v-model.number="p.qty" type="number" min="1" style="width:64px" /></td>
            <td><button class="ghost" @click="form.parts.splice(i, 1)">Sil</button></td>
          </tr>
        </tbody>
      </table>
      <div class="row-inline" style="margin:10px 0">
        <button class="ghost" @click="form.parts.push({ partNo: '', name: '', qty: 1 })">+ Parça</button>
        <label class="row-inline" style="margin-left:auto"><input type="checkbox" v-model="form.firstTimeFix" style="width:auto" /> İlk seferde çözüldü</label>
      </div>
      <button class="ok" :disabled="busy" @click="submit">Onayla ve kaydet</button>
      <div v-if="savedId" class="badge ok" style="margin-left:10px">Servis kaydı #{{ savedId }} oluşturuldu</div>
    </div>
  </div>
</template>
