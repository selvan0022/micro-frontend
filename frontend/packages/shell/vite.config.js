import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'shell',
      filename: 'remoteEntry.js',
      remotes: {
        '@enterprise/grid': 'http://localhost:5172/assets/remoteEntry.js',
        '@enterprise/forms': 'http://localhost:5174/assets/remoteEntry.js',
        '@enterprise/auth': 'http://localhost:5175/assets/remoteEntry.js',
      },
      exposes: {
        './contexts/AuthContext': './src/contexts/AuthContext.jsx',
        './stores/authStore': './src/stores/authStore.js',
        './services/authService': './src/services/authService.js',
      },
      shared: ['react', 'react-dom', 'axios', 'zustand', 'react-router-dom'],
    }),
  ],
  build: {
    target: 'esnext',
    minify: false,
    cssCodeSplit: false,
  },
  server: {
    port: 5173,
    cors: true,
  },
});
