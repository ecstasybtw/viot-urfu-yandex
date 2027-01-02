import { defineConfig } from 'vite'

const proxy = {
  '/api': { target: process.env.BACKEND_URL || 'http://127.0.0.1:8000', changeOrigin: true },
}

export default defineConfig({ server: { proxy }, preview: { proxy } })
