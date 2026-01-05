import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'auth_module',
      filename: 'remoteEntry.js',
      exposes: {
        './Auth': './src/components/Auth.jsx',
      },
      shared: ['react', 'react-dom', 'axios', 'zustand'],
    }),
  ],
  build: {
    target: 'esnext',
    minify: false,
    cssCodeSplit: false,
  },
  server: {
    port: 5175,
    cors: true,
  },
});
