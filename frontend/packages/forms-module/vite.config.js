import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import federation from '@originjs/vite-plugin-federation'

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'forms_module',
      filename: 'remoteEntry.js',
      exposes: {
        './Forms': './src/components/Forms.jsx'
      },
      shared: ['react', 'react-dom', 'axios', 'zustand']
    })
  ],
  build: {
    target: 'esnext',
    minify: false,
    cssCodeSplit: false
  },
  server: {
    port: 5174,
    cors: true
  }
})
