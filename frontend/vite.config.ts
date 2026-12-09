import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

// Proxy di sviluppo verso il backend FastAPI (porta 8000, contratto in docs/API_FASE_1.md)
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    sourcemap: false,
  },
  test: {
    environment: 'jsdom',
    setupFiles: './src/test/setup.ts',
    css: false,
  },
})
