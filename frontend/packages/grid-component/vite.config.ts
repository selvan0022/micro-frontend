import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@vitejs/plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'gridComponent',
      filename: 'remoteEntry.js',
      
      exposes: {
        './Grid': './src/components/Grid.tsx',
        './hooks': './src/hooks/index.ts',
        './types': './src/types/index.ts',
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
    port: 5172,
    origin: 'http://localhost:5172',
  },

  build: {
    target: 'es2020',
    minify: 'terser',
  },
});
