import { describe, expect, it, vi } from 'vitest';
import { r16NetworkFault } from './e2e/networkFault.mjs';

describe('R16 RAM fault boundary', () => {
  it('drops only the armed local RAM form until explicit recovery, never START or another session', () => {
    let handle;
    r16NetworkFault().configureServer({ middlewares: { use: callback => { handle = callback; } } });
    const request = (url, method = 'POST', headers = {}) => ({ url, method, resume: vi.fn(), headers: { host: '127.0.0.1:5180', origin: 'http://127.0.0.1:5180', cookie: 'antam_r16_sid=A', 'x-csrf-token': 'RAM-only', ...headers } });
    const response = () => ({ writeHead: vi.fn(), end: vi.fn(), destroy: vi.fn() });
    const foreign = response();
    handle(request('/api/r16/offline-next', 'POST', { origin: 'https://foreign.example' }), foreign, vi.fn());
    expect(foreign.writeHead).toHaveBeenCalledWith(403, expect.anything());
    const arm = response();
    handle(request('/api/r16/offline-next'), arm, vi.fn());
    expect(arm.writeHead).toHaveBeenCalledWith(200, expect.anything());
    for (const req of [request('/api/visits/a', 'PATCH', { cookie: 'antam_r16_sid=B' }), request('/api/measurements')]) {
      const next = vi.fn(); const res = response(); handle(req, res, next);
      expect(next).toHaveBeenCalledOnce(); expect(res.destroy).not.toHaveBeenCalled();
    }
    const dropped = response(); const commit = vi.fn();
    handle(request('/api/visits/a', 'PATCH'), dropped, commit);
    expect(dropped.destroy).toHaveBeenCalledOnce(); expect(commit).not.toHaveBeenCalled();
    const stillOffline = response(); handle(request('/api/visits/a', 'PATCH'), stillOffline, vi.fn());
    expect(stillOffline.destroy).toHaveBeenCalledOnce();
    handle(request('/api/r16/online'), response(), vi.fn());
    const retry = vi.fn(); handle(request('/api/visits/a', 'PATCH'), response(), retry);
    expect(retry).toHaveBeenCalledOnce();
  });
});
