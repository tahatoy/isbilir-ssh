// Arayüz duman testi: gerçek Keycloak girişiyle üç rolün ana ekranlarını açar ve ekran görüntüsü alır.
// Bilgisayardaki Chrome kullanılır (playwright-core, tarayıcı indirmez).
// Çalıştırma (servisler açıkken):  npm run test:ui     Çıktı: scripts/dev/logs/ui-*.png
import { chromium } from 'playwright-core'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const root = resolve(import.meta.dirname, '..', '..', '..')
const env = Object.fromEntries(readFileSync(resolve(root, '.env'), 'utf8').split(/\r?\n/)
  .filter((l) => /^\s*[^#][^=]*=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')).trim(), l.slice(l.indexOf('=') + 1).trim()]))
const WEB = process.env.WEB_URL ?? 'http://localhost:5173'
const out = (name) => resolve(root, 'scripts', 'dev', 'logs', `ui-${name}.png`)
const results = []
const step = (name, ok, detail = '') => { results.push({ name, ok }); console.log(`[${ok ? 'GEÇTİ' : 'KALDI'}] ${name} ${detail}`) }

const browser = await chromium.launch({ channel: 'chrome', headless: true })

async function login(username) {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'tr-TR' })
  const page = await context.newPage()
  page.on('pageerror', (e) => console.log(`  [sayfa hatası] ${e.message}`))
  await page.goto(WEB)
  await page.waitForSelector('#username', { timeout: 20000 })
  await page.fill('#username', username)
  await page.fill('#password', env.KEYCLOAK_DEMO_PASSWORD)
  await page.click('#kc-login')
  await page.waitForSelector('.topbar .user', { timeout: 60000 })
  return page
}

try {
  // 1) Saha teknisyeni: talepler ve teşhis asistanı
  const tech = await login('demo.teknisyen')
  await tech.waitForSelector('.gauges', { timeout: 15000 })
  step('teknisyen.panel', (await tech.locator('.gauge').count()) === 6)
  await tech.goto(`${WEB}/tickets`)
  await tech.waitForSelector('tr.row', { timeout: 15000 })
  step('teknisyen.talepler', (await tech.locator('tr.row').count()) > 0)
  await tech.locator('tr.row').first().click()
  await tech.waitForSelector('text=Talep #', { timeout: 10000 })
  await tech.screenshot({ path: out('tickets') })

  await tech.goto(`${WEB}/assistant?serial=X300-2025-000001`)
  await tech.locator('.messages button').first().click()
  await tech.waitForSelector('.msg.assistant .meta', { timeout: 120000 })
  const sources = await tech.locator('.msg.assistant .sources li').count()
  step('teknisyen.asistan', sources > 0, `(${sources} kaynak)`)
  await tech.screenshot({ path: out('assistant'), fullPage: true })

  // 2) SSH yöneticisi: onay kuyruğu
  const mgr = await login('demo.yonetici')
  await mgr.waitForSelector('.gauges', { timeout: 15000 })
  await mgr.waitForSelector('.hazard', { timeout: 30000 })
  step('yonetici.panel_trend_uyarisi', (await mgr.locator('.hazard').count()) > 0)
  await mgr.screenshot({ path: out('dashboard'), fullPage: true })
  await mgr.goto(`${WEB}/analytics`)
  await mgr.waitForSelector('.hazard, .alert', { timeout: 30000 })
  await mgr.screenshot({ path: out('analytics'), fullPage: true })
  await mgr.goto(`${WEB}/approvals`)
  await mgr.waitForSelector('.crumb:has-text("Onaylar")')
  await mgr.waitForTimeout(1500)
  step('yonetici.onaylar', true, `(${await mgr.locator('tr.row').count()} bekleyen)`)
  if (await mgr.locator('tr.row').count()) await mgr.locator('tr.row').first().click()
  await mgr.screenshot({ path: out('approvals') })
  await mgr.goto(`${WEB}/reports`)
  await mgr.waitForSelector('.crumb:has-text("AI kullanımı")')
  await mgr.waitForSelector('td', { timeout: 10000 })
  step('yonetici.rapor', (await mgr.locator('tbody tr').count()) > 0)
  await mgr.screenshot({ path: out('reports') })

  // 3) Garanti uzmanı: iki katmanlı ön değerlendirme
  const war = await login('demo.garanti')
  await war.goto(`${WEB}/warranty`)
  await war.waitForSelector('tr.row', { timeout: 15000 })
  await war.locator('tr.row').first().click()
  await war.click('button:has-text("AI ön değerlendirme")')
  await war.waitForSelector('button:has-text("AI ön değerlendirme"):not([disabled])', { timeout: 60000 })
  await war.waitForSelector('text=2. katman: AI önerisi', { timeout: 5000 })
  step('garanti.on_degerlendirme', true)
  await war.screenshot({ path: out('warranty'), fullPage: true })
} catch (e) {
  step('beklenmeyen hata', false, e.message)
  for (const ctx of browser.contexts()) for (const pg of ctx.pages()) await pg.screenshot({ path: out(`hata-${Date.now()}`) }).catch(() => {})
} finally {
  await browser.close()
}
const failed = results.filter((r) => !r.ok).length
console.log(`${results.length - failed}/${results.length} adım geçti.`)
process.exit(failed ? 1 : 0)
