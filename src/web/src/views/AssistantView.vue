<script setup>
import { nextTick, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, fmtUsd, label } from '../api'
import ErrorBox from '../components/ErrorBox.vue'
import MarkdownText from '../components/MarkdownText.vue'

const route = useRoute()
const serial = ref(route.query.serial ?? '')
const ticketId = ref(route.query.ticket ? Number(route.query.ticket) : null)
const input = ref('')
const messages = ref([])
const busy = ref(false)
const error = ref(null)
const box = ref(null)

const examples = [
  'E-204 hatası veriyor, basınç düşük. Olası nedenler ve kontrol adımları?',
  'Bu makinenin son servis kayıtlarını özetle.',
  'HP-3001 stokta var mı? Varsa 1 adet sipariş taslağı oluştur.',
]

async function send(text) {
  const message = (text ?? input.value).trim()
  if (!message || busy.value) return
  error.value = null
  const history = messages.value.map(({ role, content }) => ({ role, content }))
  messages.value.push({ role: 'user', content: message })
  input.value = ''
  busy.value = true
  await scroll()
  try {
    const r = await api('/api/assistant/chat', {
      method: 'POST',
      body: { message, history, serialNo: serial.value || null, ticketId: ticketId.value },
    })
    messages.value.push({ role: 'assistant', content: r.answer, reply: r })
  } catch (e) {
    error.value = e.message
    messages.value.pop()
    input.value = message
  } finally {
    busy.value = false
    await scroll()
  }
}

async function scroll() {
  await nextTick()
  box.value?.scrollTo({ top: box.value.scrollHeight, behavior: 'smooth' })
}

const toolLabel = {
  get_machine: 'Makine bilgisi', get_service_history: 'Servis geçmişi', search_manuals: 'Doküman araması',
  find_similar_cases: 'Benzer vakalar', check_part_stock: 'Parça/stok', draft_part_order: 'Sipariş taslağı',
  draft_customer_reply: 'Müşteri yanıtı taslağı',
}
</script>

<template>
  <div class="grid2" style="grid-template-columns: minmax(0, 2.2fr) minmax(0, 1fr)">
    <div class="card chat">
      <div class="page-head" style="margin-bottom:8px">
        <div>
          <h1>Teşhis asistanı</h1>
          <div class="muted">Kılavuz, bülten, benzer vakalar ve makine geçmişiyle çalışır. Sipariş ve müşteri yanıtları yalnızca onaya gönderilir.</div>
        </div>
      </div>
      <div ref="box" class="messages">
        <div v-if="!messages.length" class="muted">
          <p>Örnek sorular:</p>
          <button v-for="ex in examples" :key="ex" class="ghost" style="display:block;margin:4px 0;text-align:left" @click="send(ex)">{{ ex }}</button>
        </div>
        <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
          <MarkdownText v-if="m.role === 'assistant'" :text="m.content" />
          <span v-else>{{ m.content }}</span>
          <div v-if="m.reply" class="meta">
            <div v-if="m.reply.approvals.length" class="note">
              <strong>Onaya gönderildi:</strong>
              <span v-for="a in m.reply.approvals" :key="a.id"> #{{ a.id }} {{ label(a.type) }} — {{ a.summary }}</span>
              <RouterLink to="/approvals"> (Onaylar)</RouterLink>
            </div>
            <div v-if="Object.keys(m.reply.masked ?? {}).length" class="badge info" style="margin-bottom:4px">
              KVKK: {{ Object.entries(m.reply.masked).map(([k, v]) => `${v} ${k.toLowerCase()}`).join(', ') }} modele maskeli gönderildi
            </div>
            <div v-if="m.reply.citations.length">
              <strong>Kaynaklar</strong>
              <ol class="sources">
                <li v-for="c in m.reply.citations" :key="c.ref">[{{ c.ref }}] {{ c.sectionPath }}</li>
              </ol>
            </div>
            <details>
              <summary>{{ m.reply.toolCalls.length }} araç çağrısı · {{ m.reply.model }} · {{ m.reply.inputTokens + m.reply.outputTokens }} token · {{ fmtUsd(m.reply.costUsd) }} · {{ (m.reply.latencyMs / 1000).toFixed(1) }} sn</summary>
              <ul>
                <li v-for="(t, j) in m.reply.toolCalls" :key="j">
                  <span class="badge" :class="t.ok ? 'ok' : 'bad'">{{ toolLabel[t.name] ?? t.name }}</span>
                  <code style="font-size:12px"> {{ JSON.stringify(t.arguments) }}</code> → {{ t.summary }} ({{ t.latencyMs }} ms)
                </li>
              </ul>
              <div v-for="w in m.reply.warnings" :key="w" class="badge warn">{{ w }}</div>
            </details>
          </div>
        </div>
        <div v-if="busy" class="msg assistant muted">Araçlar çalışıyor, kaynaklar taranıyor…</div>
      </div>
      <ErrorBox :error="error" />
      <form class="composer" @submit.prevent="send()">
        <textarea v-model="input" rows="2" placeholder="Belirtiyi, hata kodunu ya da sorunuzu yazın…" @keydown.enter.exact.prevent="send()" />
        <button class="primary" :disabled="busy || !input.trim()">Gönder</button>
      </form>
    </div>

    <div class="card">
      <h2>Bağlam</h2>
      <label class="field"><span>Makine seri no</span><input v-model="serial" placeholder="örn. X300-2025-000001 (boş)"></label>
      <label class="field"><span>Talep no</span><input v-model.number="ticketId" type="number" placeholder="(isteğe bağlı)"></label>
      <button @click="messages = []">Yeni konuşma</button>
      <p class="muted" style="margin-top:14px">
        Asistan yalnızca sizin yetkinizdeki verilere erişir: araçlar API'ye sizin oturumunuzla gider.
        Her soru, kullanılan kaynaklar, araç çağrıları ve maliyetiyle birlikte denetim kaydına yazılır.
      </p>
    </div>
  </div>
</template>
