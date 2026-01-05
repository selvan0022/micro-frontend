import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'shell',
      filename: 'remoteEntry.js',
      
      // Shared dependencies between host and remotes
      shared: [
        {
          react: {
            singleton: true,
            requiredVersion: '^18.2.0',
            strictVersion: false,
          },
          'react-dom': {
            singleton: true,
            requiredVersion: '^18.2.0',
            strictVersion: false,
          },
          zustand: {
            singleton: true,
            requiredVersion: '^4.4.0',
            strictVersion: false,
          },
          '@mui/material': {
            singleton: true,
            requiredVersion: '^5.14.0',
            strictVersion: false,
          },
          'react-router-dom': {
            singleton: true,
            requiredVersion: '^6.20.0',
            strictVersion: false,
          },
        },
      ],
      
      // Remote modules
      remotes: {
        gridComponent: 'http://localhost:5172/assets/remoteEntry.js',
        authModule: 'http://localhost:5173/assets/remoteEntry.js',
        formsModule: 'http://localhost:5174/assets/remoteEntry.js',
        uiComponents: 'http://localhost:5175/assets/remoteEntry.js',
      },
    }),
  ],

  server: {
    port: 5173,
    origin: 'http://localhost:5173',
  },

  build: {
    target: 'es2020',
    minify: 'terser',
    rollupOptions: {
      input: 'index.html',
    },
  },

  resolve: {
    alias: {
      '@': '/src',
    },
  },
});
