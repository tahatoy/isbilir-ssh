import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// API adresi .env.local içinde VITE_API_URL ile değiştirilebilir (varsayılan: Visual Studio'nun 5080 portu).
export default defineConfig({
  plugins: [vue()],
  server: { port: 5173, strictPort: true },
})
