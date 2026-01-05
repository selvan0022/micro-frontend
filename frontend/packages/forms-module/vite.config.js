import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'formsModule',
      filename: 'remoteEntry.js',
      
      exposes: {
        './Forms': './src/components/Forms.jsx',
        './FormCreate': './src/components/FormCreate.jsx',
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
    port: 5174,
    origin: 'http://localhost:5174',
  },

  build: {
    target: 'es2020',
    minify: 'terser',
    rollupOptions: {
      input: 'index.html',
    },
  },
});
