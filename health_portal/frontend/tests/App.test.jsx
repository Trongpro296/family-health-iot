import { StrictMode } from 'react';
import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import { DEV_ORIGIN, FIXTURE_ORIGIN, rewriteDevProxyOrigin } from '../src/dev/proxyOrigin.js';

function jsonResponse(payload, status = 200) {
  const raw = JSON.stringify(payload);
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => raw,
  };
}

describe('Dev proxy origin rewriting', () => {
  it('rewrites only the exact dev frontend origin to the fixture origin', () => {
    expect(rewriteDevProxyOrigin(DEV_ORIGIN)).toBe(FIXTURE_ORIGIN);
    expect(rewriteDevProxyOrigin('http://localhost:5175')).toBe('http://localhost:5175');
    expect(rewriteDevProxyOrigin('https://foreign.example')).toBe('https://foreign.example');
    expect(rewriteDevProxyOrigin(undefined)).toBeNull();
  });
});

describe('R05 UI session, CSRF, StrictMode, and member-scoped cache', () => {
  const originalFetch = globalThis.fetch;

  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
    sessionStorage.clear();
  });

  afterEach(() => {
    globalThis.fetch = originalFetch;
    localStorage.clear();
    sessionStorage.clear();
  });

  it('mounts safely under StrictMode without automatic mutations and supports demo -> logout', async () => {
    const user = userEvent.setup();
    const calls = [];
    const fetchMock = vi.fn(async (url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      calls.push({ url, method, headers: options.headers || {} });
      if (url === '/api/bootstrap') {
        return jsonResponse({ login_ready: false, name: 'An Tâm', control_enabled: false });
      }
      if (url === '/api/session') {
        return jsonResponse({ error: 'no_session' }, 401);
      }
      if (url === '/api/demo' && method === 'POST') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_demo_123',
          context: {
            site_id: 'site_demo_01',
            login: 'nguoi_van_hanh',
            role: 'operator',
            site_name: 'Điểm tiếp nhận minh họa',
          },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [
            {
              _id: 'pat_a',
              display_name: 'Nguyễn Minh An',
              birth: { precision: 'year', value: 1985 },
              version: 1,
              last_measurement_at: '2026-12-03T01:30:00+00:00',
            },
            {
              _id: 'pat_b',
              display_name: 'Trần Ngọc Mai',
              birth: null,
              version: 1,
              last_measurement_at: null,
            },
          ],
          limit: 100,
          server_time: '2026-12-03T03:00:00+00:00',
        });
      }
      if (url === '/api/family/pat_a/history') {
        return jsonResponse({
          patient_id: 'pat_a',
          visits: [{ _id: 'vis_a1', status: 'completed' }],
          results: [
            {
              _id: 'res_a1',
              assessment_id: 'vis_a1',
              computed_at: '2026-12-03T01:30:00+00:00',
              metrics: { pulse: { value: 78 }, spo2: { value: 98.1 }, temp: { value: 35.1 } },
            },
          ],
          truncated: false,
          limit_visits: 100,
          limit_results: 500,
          server_time: '2026-12-03T03:00:00+00:00',
        });
      }
      if (url === '/api/devices') {
        return jsonResponse({
          devices: [{ device_id: 'esp32-demo-01', mode: 'HOME_ASSESSMENT', status: 'online' }],
          control_enabled: true,
        });
      }
      if (url === '/api/logout' && method === 'POST') {
        expect(options.headers['X-CSRF-Token']).toBe('csrf_demo_123');
        return jsonResponse({ ok: true });
      }
      throw new Error(`Unexpected fetch: ${method} ${url}`);
    });

    globalThis.fetch = fetchMock;
    const isolatedClient = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <StrictMode>
        <AppProviders queryClient={queryClient} client={isolatedClient} sessionPollIntervalMs={0}>
          <MemoryRouter>
            <App />
          </MemoryRouter>
        </AppProviders>
      </StrictMode>,
    );

    await waitFor(() => {
      expect(calls.some((c) => c.url === '/api/bootstrap')).toBe(true);
      expect(calls.some((c) => c.url === '/api/session')).toBe(true);
    });
    // StrictMode mount must NEVER trigger POST/PATCH mutations automatically
    expect(calls.filter((c) => c.method !== 'GET')).toHaveLength(0);

    await user.click(await screen.findByText('Mở bản minh họa gia đình'));

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'Tổng quan gia đình' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /^Tài khoản:/ }));
    expect(await screen.findByText('Phiên minh họa đang mở')).toBeInTheDocument();
    expect(within(screen.getByRole('dialog')).getByText('nguoi_van_hanh')).toBeInTheDocument();
    expect(screen.getByText(/CSRF sẵn sàng/)).toBeInTheDocument();

    // Token/PHI must never be persisted to Web Storage
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);

    await user.click(screen.getByRole('button', { name: 'Đăng xuất minh họa' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: 'Mở bản minh họa gia đình' })).toBeInTheDocument();
    });
    expect(queryClient.getQueryData(['scope'])).toBeUndefined();
  });

  it('cancels out-of-order member history response A and prevents member A data from overwriting member B', async () => {
    const user = userEvent.setup();
    let rejectOrResolveMemberA;

    const fetchMock = vi.fn((url, options = {}) => {
      if (url === '/api/bootstrap') {
        return Promise.resolve(
          jsonResponse({ login_ready: false, name: 'An Tâm', control_enabled: false }),
        );
      }
      if (url === '/api/session') {
        return Promise.resolve(
          jsonResponse({
            demo: true,
            control_enabled: true,
            csrf: 'csrf_restore',
            context: {
              site_id: 'site_1',
              login: 'nguoi_van_hanh',
              role: 'operator',
            },
          }),
        );
      }
      if (url === '/api/family') {
        return Promise.resolve(
          jsonResponse({
            members: [
              { _id: 'pat_a', display_name: 'Nguyễn Minh An', birth: { precision: 'year', value: 1985 }, version: 1 },
              { _id: 'pat_b', display_name: 'Trần Ngọc Mai', birth: { precision: 'year', value: 1975 }, version: 1 },
            ],
            server_time: '2026-12-03T03:00:00+00:00',
          }),
        );
      }
      if (url === '/api/devices') {
        return Promise.resolve(jsonResponse({ devices: [], control_enabled: true }));
      }
      if (url === '/api/family/pat_a/history') {
        return new Promise((resolve, reject) => {
          rejectOrResolveMemberA = { resolve, reject, signal: options.signal };
          options.signal?.addEventListener('abort', () => {
            reject(new DOMException('Aborted', 'AbortError'));
          });
        });
      }
      if (url === '/api/family/pat_b/history') {
        return Promise.resolve(
          jsonResponse({
            patient_id: 'pat_b',
            visits: [{ _id: 'vis_b1' }],
            results: [
              {
                _id: 'res_b1',
                assessment_id: 'vis_b1',
                computed_at: '2026-12-03T02:00:00+00:00',
                metrics: { bpm: { value: 64, technical_valid: true }, spo2: { value: 99.0, technical_valid: true }, surface_temperature: { value: 36.2, technical_valid: true } },
              },
            ],
            server_time: '2026-12-03T03:00:00+00:00',
          }),
        );
      }
      return Promise.reject(new Error(`Unexpected URL: ${url}`));
    });

    const isolatedClient = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <AppProviders queryClient={queryClient} client={isolatedClient} sessionPollIntervalMs={0}>
        <MemoryRouter>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    const select = await screen.findByLabelText('Thành viên biểu đồ');
    await waitFor(() => {
      expect(select.querySelectorAll('option').length).toBe(2);
    });

    // Ensure member A's slow request has started before switching to member B
    await waitFor(() => {
      expect(rejectOrResolveMemberA).toBeTruthy();
    });

    // Switch rapidly to member B before member A settles
    await user.selectOptions(select, 'pat_b');

    expect(rejectOrResolveMemberA.signal.aborted).toBe(true);
    await waitFor(() => {
      expect(screen.getByText('64')).toBeInTheDocument();
    });

    // Simulate a rogue delayed resolution attempt for A -> UI must still hold B (64 bpm, not A)
    rejectOrResolveMemberA.resolve(
      jsonResponse({
        patient_id: 'pat_a',
        visits: [{ _id: 'vis_a1' }],
        results: [
          {
            _id: 'res_a1',
            assessment_id: 'vis_a1',
            computed_at: '2026-12-03T01:00:00+00:00',
            metrics: { bpm: { value: 111, technical_valid: true }, spo2: { value: 95.0, technical_valid: true }, surface_temperature: { value: 37.5, technical_valid: true } },
          },
        ],
      }),
    );

    await new Promise((r) => setTimeout(r, 20));
    expect(screen.getByText('64')).toBeInTheDocument();
    expect(screen.queryByText('111')).not.toBeInTheDocument();
  });

  it('never shows sample metrics while an authenticated family request is pending', async () => {
    let resolveFamily;
    const pendingFamily = new Promise((resolve) => { resolveFamily = resolve; });
    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false });
      if (url === '/api/session') return jsonResponse({ demo: true, csrf: 'test_csrf', context: { site_id: 'site_test', login: 'operator' } });
      if (url === '/api/family') return pendingFamily;
      if (url === '/api/devices') return jsonResponse({ devices: [{ _id: 'TEST-HOME-DEMO', ready_for_request: false, busy: true }] });
      throw new Error(`Unexpected URL: ${url}`);
    });
    render(<AppProviders queryClient={createAppQueryClient()} client={createApiClient({ fetchImpl: fetchMock })} sessionPollIntervalMs={0}><MemoryRouter><App /></MemoryRouter></AppProviders>);
    await screen.findByText('Đang tải danh sách thành viên…');
    expect(screen.queryByText('80')).not.toBeInTheDocument();
    expect(screen.queryByText('97.5')).not.toBeInTheDocument();
    expect(screen.getAllByText('—').length).toBeGreaterThan(0);
    expect(await screen.findByRole('region', { name: 'Kết nối hệ thống' })).toBeInTheDocument();
    resolveFamily(jsonResponse({ members: [] }));
    await screen.findByRole('heading', { name: 'Chưa chọn thành viên', exact: true });
    expect(screen.queryByText('Nguyễn Minh An')).not.toBeInTheDocument();
  });

  it('preserves session and unsaved form input when network error occurs, unlike 401 expiry', async () => {
    const user = userEvent.setup();
    let failSessionCheckMode = 'ok';

    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') {
        return jsonResponse({ login_ready: false, name: 'An Tâm', control_enabled: false });
      }
      if (url === '/api/session') {
        if (failSessionCheckMode === 'network') {
          throw new TypeError('Failed to fetch');
        }
        if (failSessionCheckMode === 'expired') {
          return jsonResponse({ error: 'Phiên hết hạn.' }, 401);
        }
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_keep_1',
          context: { site_id: 'site_1', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [{ _id: 'pat_1', display_name: 'Nguyễn Minh An', version: 1 }],
          server_time: '2026-12-03T03:00:00+00:00',
        });
      }
      if (url === '/api/family/pat_1/history') {
        return jsonResponse({ patient_id: 'pat_1', visits: [], results: [] });
      }
      if (url === '/api/visits?patient_id=pat_1') {
        return jsonResponse({ visits: [] });
      }
      if (url === '/api/devices') {
        return jsonResponse({ devices: [], control_enabled: true });
      }
      throw new Error(`Unexpected URL: ${url}`);
    });

    const isolatedClient = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <AppProviders queryClient={queryClient} client={isolatedClient} sessionPollIntervalMs={0}>
        <MemoryRouter>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    await screen.findByRole('heading', { name: 'Tổng quan gia đình' });
    await user.click(await screen.findByRole('button', { name: /Lần theo dõi$/ }));
    const noteBox = await screen.findByLabelText(/Mục đích/);
    await user.clear(noteBox);
    await user.type(noteBox, 'Chưa bấm lưu vì mất mạng');

    // Open session dialog and trigger network error on refreshSession
    await user.click(screen.getByRole('button', { name: /^Tài khoản:/ }));
    expect(await screen.findByText('Phiên minh họa đang mở')).toBeInTheDocument();

    failSessionCheckMode = 'network';
    await user.click(screen.getByRole('button', { name: 'Kiểm tra lại phiên' }));

    // Session remains active AND form note stays intact on network error
    await waitFor(() => {
      expect(screen.getAllByText(/Chưa kết nối được dịch vụ/).length).toBeGreaterThan(0);
    });
    expect(screen.getByText('Phiên minh họa đang mở')).toBeInTheDocument();
    expect(noteBox).toHaveValue('Chưa bấm lưu vì mất mạng');

    // Now simulate real 401 expiration -> session clears immediately
    failSessionCheckMode = 'expired';
    await user.click(screen.getByRole('button', { name: 'Kiểm tra lại phiên' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: 'Mở bản minh họa gia đình' })).toBeInTheDocument();
    });
    expect(isolatedClient.isAuthenticated()).toBe(false);
    expect(isolatedClient.getCsrfToken()).toBe('');
  });
});
