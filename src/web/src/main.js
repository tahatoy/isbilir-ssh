import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import { initAuth } from './auth'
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
    { path: '/', redirect: '/tickets' },
    { path: '/tickets', component: TicketsView },
    { path: '/assistant', component: AssistantView },
    { path: '/approvals', component: ApprovalsView },
    { path: '/warranty', component: WarrantyView },
    { path: '/reports', component: ReportsView },
    { path: '/service-report', component: ServiceReportView },
    { path: '/analytics', component: AnalyticsView },
  ],
})

initAuth()
  .then(() => createApp(App).use(router).mount('#app'))
  .catch((e) => {
    document.getElementById('app').innerHTML =
      `<div style="padding:2rem;font-family:sans-serif">Keycloak'a bağlanılamadı (${e?.error ?? e}). Keycloak çalışıyor mu? (http://localhost:8081)</div>`
  })
