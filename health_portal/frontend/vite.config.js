import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { FIXTURE_ORIGIN, rewriteDevProxyOrigin } from './src/dev/proxyOrigin.js';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: { manifest: true },
  server: {
    host: '127.0.0.1',
    port: 5175,
    strictPort: true,
    proxy: {
      '/api': {
        target: FIXTURE_ORIGIN,
        changeOrigin: true,
        configure(proxy) {
          proxy.on('proxyReq', (proxyReq, req) => {
            const incomingOrigin = req.headers.origin;
            if (incomingOrigin) {
              proxyReq.setHeader('origin', rewriteDevProxyOrigin(incomingOrigin));
            }
          });
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: './tests/setup.js',
    include: ['tests/**/*.test.{js,jsx}'],
  },
});

