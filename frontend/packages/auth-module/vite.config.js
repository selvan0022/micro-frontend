import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'authModule',
      filename: 'remoteEntry.js',
      
      exposes: {
        './Auth': './src/components/Auth.jsx',
        './UserManagement': './src/components/UserManagement.jsx',
      },
      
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
          '@mui/material': {
            singleton: true,
            requiredVersion: '^5.14.0',
            strictVersion: false,
          },
          zustand: {
            singleton: true,
            requiredVersion: '^4.4.0',
            strictVersion: false,
          },
        },
      ],
    }),
  ],

  server: {
    port: 5175,
    origin: 'http://localhost:5175',
  },

  build: {
    target: 'es2020',
    minify: 'terser',
    rollupOptions: {
      input: 'index.html',
    },
  },
});
