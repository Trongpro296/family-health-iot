// Only imported by the R16 dev config. Drop RAM form requests until recovery,
// before proxy/backend commit, to exercise fetch's network-error path.
export function r16NetworkFault() {
  return {
    name: 'r16-ram-network-fault',
    configureServer(server) {
      const armed = new Set();
      server.middlewares.use((req, res, next) => {
        const cookie = req.headers.cookie?.match(/(?:^|;\s*)antam_r16_sid=([^;]+)/)?.[1];
        const originOk = req.headers.host === '127.0.0.1:5180' && req.headers.origin === 'http://127.0.0.1:5180';
        if (req.url === '/api/r16/offline-next' || req.url === '/api/r16/online') {
          if (req.method !== 'POST' || !originOk || !cookie || !req.headers['x-csrf-token']) {
            res.writeHead(403, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: 'R16 same-origin RAM session required' }));
            return;
          }
          req.resume();
          const offline = req.url === '/api/r16/offline-next';
          if (offline) armed.add(cookie); else armed.delete(cookie);
          res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
          res.end(JSON.stringify({ action: offline ? 'offline_next' : 'online', ram_only: true }));
          return;
        }
        if (originOk && cookie && armed.has(cookie) && req.method === 'PATCH'
            && /^\/api\/(visits|patients)\//.test(req.url)) {
          req.resume();
          res.destroy();
          return;
        }
        next();
      });
    },
  };
}
