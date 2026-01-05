import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import federation from '@originjs/vite-plugin-federation'

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'grid_component',
      filename: 'remoteEntry.js',
      exposes: {
        './Grid': './src/components/Grid.jsx'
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
    port: 5172,
    cors: true
  }
})
