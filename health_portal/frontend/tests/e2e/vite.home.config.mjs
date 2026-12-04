import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { rewriteDevProxyOrigin } from '../../src/dev/proxyOrigin.js';

// Manual physical acceptance only. Automated browser flow refuses this origin.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: '127.0.0.1', port: 5181, strictPort: true, cors: false,
    proxy: { '/api': {
      target: 'http://127.0.0.1:8603', changeOrigin: true,
      configure(proxy) {
        proxy.on('proxyReq', (req, incoming) => {
          if (incoming.headers.origin) req.setHeader('origin', rewriteDevProxyOrigin(incoming.headers.origin, 'http://127.0.0.1:5181', 'http://127.0.0.1:8603'));
        });
      },
    } },
  },
});
