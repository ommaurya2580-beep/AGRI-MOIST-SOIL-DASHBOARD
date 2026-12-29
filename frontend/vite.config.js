// Updated: 2026-12-29
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api/v1/disease/predict': {
        target: 'https://terraleaf-disease-api.onrender.com',
        changeOrigin: true,
        secure: true,
      },
      '/api/pest/predict': {
        target: 'https://wheat-pest-api.onrender.com',
        changeOrigin: true,
        secure: true,
      },
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
      }
    }
  },
  base: './',
})
