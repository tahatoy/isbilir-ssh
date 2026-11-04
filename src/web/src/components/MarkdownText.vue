<script setup>
import { computed } from 'vue'

// Asistan cevaplarındaki basit Markdown (başlık, kalın, liste, kod) güvenli biçimde gösterilir:
// önce tüm HTML kaçışlanır, sonra yalnızca izin verilen birkaç etiket eklenir (XSS'e karşı).
const props = defineProps({ text: { type: String, default: '' } })
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const html = computed(() => {
  const lines = esc(props.text).split('\n')
  const out = []
  let list = null
  for (const raw of lines) {
    const line = raw
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\[(S\d+(?:\s*,\s*S\d+)*)\]/g, '<sup class="cite">[$1]</sup>')
    const bullet = line.match(/^\s*(?:[-*]|\d+\.)\s+(.*)$/)
    if (bullet) {
      const ordered = /^\s*\d+\./.test(line)
      if (!list) { list = ordered ? 'ol' : 'ul'; out.push(`<${list}>`) }
      out.push(`<li>${bullet[1]}</li>`)
      continue
    }
    if (list) { out.push(`</${list}>`); list = null }
    const h = line.match(/^#{1,4}\s+(.*)$/)
    if (h) out.push(`<h4>${h[1]}</h4>`)
    else if (/^-{3,}$/.test(line.trim())) out.push('<hr>')
    else if (line.trim()) out.push(`<p>${line}</p>`)
  }
  if (list) out.push(`</${list}>`)
  return out.join('')
})
</script>
<template>
  <div class="md" v-html="html" />
</template>
<style>
.md p { margin: 0 0 6px; }
.md h4 { margin: 10px 0 4px; font-size: 14px; }
.md ul, .md ol { margin: 4px 0 8px; padding-left: 20px; }
.md code { background: #f1f3f6; padding: 0 4px; border-radius: 4px; font-size: 12.5px; }
.md hr { border: none; border-top: 1px solid var(--line); margin: 8px 0; }
.md sup.cite { color: var(--info); font-weight: 600; font-size: 11px; }
</style>
