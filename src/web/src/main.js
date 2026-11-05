import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import { initAuth } from './auth'
import DashboardView from './views/DashboardView.vue'
import TicketsView from './views/TicketsView.vue'
import AssistantView from './views/AssistantView.vue'
import ApprovalsView from './views/ApprovalsView.vue'
import WarrantyView from './views/WarrantyView.vue'
import ReportsView from './views/ReportsView.vue'
import ServiceReportView from './views/ServiceReportView.vue'
import AnalyticsView from './views/AnalyticsView.vue'
import './style.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/dashboard', component: DashboardView, meta: { title: 'Panel', subtitle: 'Bugünkü iş yükü ve uyarılar' } },
    { path: '/tickets', component: TicketsView, meta: { title: 'Talepler', subtitle: 'Gelen talepler, AI sınıflandırması ve atama' } },
    { path: '/service-report', component: ServiceReportView, meta: { title: 'Sesli servis raporu', subtitle: 'Sahadan sesli not, onaylı form' } },
    { path: '/assistant', component: AssistantView, meta: { title: 'Teşhis asistanı', subtitle: 'Kılavuz, servis geçmişi ve benzer vakalarla' } },
    { path: '/approvals', component: ApprovalsView, meta: { title: 'Onaylar', subtitle: 'Parça siparişleri ve müşteri yanıtları' } },
    { path: '/warranty', component: WarrantyView, meta: { title: 'Garanti', subtitle: 'Talepler, AI ön değerlendirmesi ve karar' } },
    { path: '/analytics', component: AnalyticsView, meta: { title: 'Analiz ve trendler', subtitle: 'Doğal dilde soru, trend uyarıları, arıza kümeleri' } },
    { path: '/reports', component: ReportsView, meta: { title: 'AI kullanımı', subtitle: 'Departman bazında çağrı, maliyet ve gecikme' } },
  ],
})
initAuth()
  .then(() => createApp(App).use(router).mount('#app'))
  .catch((e) => {
    document.getElementById('app').innerHTML =
      `<div style="padding:2rem;font-family:sans-serif">Keycloak'a bağlanılamadı (${e?.error ?? e}). Keycloak çalışıyor mu? (http://localhost:8081)</div>`
  })
