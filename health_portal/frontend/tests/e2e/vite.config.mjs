import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { rewriteDevProxyOrigin } from '../../src/dev/proxyOrigin.js';
import { r16NetworkFault } from './networkFault.mjs';

// Only the dedicated R16 frontend can rewrite Origin to its dedicated RAM fixture.
export default defineConfig({
  plugins: [react(), tailwindcss(), r16NetworkFault()],
  server: {
    host: '127.0.0.1', port: 5180, strictPort: true, cors: false,
    proxy: { '/api': {
      target: 'http://127.0.0.1:8602', changeOrigin: true,
      configure(proxy) {
        proxy.on('proxyReq', (req, incoming) => {
          if (incoming.headers.origin) req.setHeader('origin', rewriteDevProxyOrigin(incoming.headers.origin, 'http://127.0.0.1:5180', 'http://127.0.0.1:8602'));
        });
      },
    } },
  },
});
