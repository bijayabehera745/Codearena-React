import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Monaco also ships an embedded sanitizer. Use the audited package for that import.
  resolve: { alias: [{ find: './dompurify/dompurify.js', replacement: 'dompurify' }] },
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
})
