import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  canApproveDeletion,
  getRoleMeta,
  sanitizeReturnTo,
} from '../src/features/auth/index.js';

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

function LocationProbe() {
  const loc = useLocation();
  return (
    <output data-testid="location-probe">
      {loc.pathname}
      {loc.search}
    </output>
  );
}

describe('R07 permissions & return path helpers', () => {
  it('sanitizes returnTo paths and evaluates operator vs admin permissions strictly', () => {
    expect(sanitizeReturnTo('/members/pat_b/history?page=2')).toBe('/members/pat_b/history?page=2');
    expect(sanitizeReturnTo('/login')).toBe('/overview');
    expect(sanitizeReturnTo('/')).toBe('/overview');
    expect(sanitizeReturnTo('https://foreign.example/phish')).toBe('/overview');
    expect(sanitizeReturnTo('//foreign.example/phish')).toBe('/overview');

    const opSession = { context: { role: 'operator' } };
    const adminSession = { context: { role: 'admin' } };
    expect(getRoleMeta(opSession)).toMatchObject({ role: 'operator', isAdmin: false, isOperator: true });
    expect(getRoleMeta(adminSession)).toMatchObject({ role: 'admin', isAdmin: true, isOperator: false });
    expect(canApproveDeletion(opSession)).toBe(false);
    expect(canApproveDeletion(adminSession)).toBe(true);
    expect(canApproveDeletion(null)).toBe(false);
  });
});

describe('R07 login flow, ProtectedRoute, RBAC, and logout/401 hygiene', () => {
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

  it('blocks protected data routes before auth, keeps username on wrong password, and returns to deep route after login', async () => {
    const user = userEvent.setup();
    let authed = false;
    let resolveSession;

    const fetchMock = vi.fn((url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      if (url === '/api/bootstrap') {
        return Promise.resolve(
          jsonResponse({ login_ready: true, name: 'An Tâm', control_enabled: true }),
        );
      }
      if (url === '/api/session') {
        if (!authed && !resolveSession) {
          return new Promise((resolve) => {
            resolveSession = () => resolve(jsonResponse({ error: 'no_session' }, 401));
          });
        }
        return Promise.resolve(
          authed
            ? jsonResponse({
                demo: false,
                csrf: 'csrf_prod_1',
                context: { site_id: 'site_prod', site_name: 'Gia đình nhà A', login: 'bo_an', role: 'operator' },
              })
            : jsonResponse({ error: 'no_session' }, 401),
        );
      }
      if (url === '/api/login' && method === 'POST') {
        const body = JSON.parse(options.body);
        if (body.password !== 'matkhau-dung') {
          return Promise.resolve(jsonResponse({ error: 'Sai tên đăng nhập hoặc mật khẩu.' }, 401));
        }
        authed = true;
        return Promise.resolve(
          jsonResponse({
            demo: false,
            csrf: 'csrf_prod_1',
            context: { site_id: 'site_prod', site_name: 'Gia đình nhà A', login: 'bo_an', role: 'operator' },
          }),
        );
      }
      if (url === '/api/family') {
        return Promise.resolve(
          jsonResponse({
            members: [{ _id: 'pat_b', display_name: 'Trần Ngọc Mai', birth: { precision: 'year', value: 1975 }, version: 1 }],
            server_time: '2026-12-03T03:00:00+00:00',
          }),
        );
      }
      if (url === '/api/family/pat_b/history') {
        return Promise.resolve(
          jsonResponse({
            patient_id: 'pat_b',
            visits: [],
            results: [],
            server_time: '2026-12-03T03:00:00+00:00',
          }),
        );
      }
      if (url === '/api/devices') {
        return Promise.resolve(jsonResponse({ devices: [] }));
      }
      return Promise.reject(new Error(`Unexpected URL: ${method} ${url}`));
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    render(
      <AppProviders queryClient={createAppQueryClient()} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members/pat_b/history?page=2']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // During initial GET /api/session check, protected member data is blocked cleanly
    expect(await screen.findByRole('heading', { name: 'Đang kiểm tra phiên làm việc…' })).toBeInTheDocument();
    expect(screen.queryByText('Trần Ngọc Mai')).not.toBeInTheDocument();

    resolveSession();

    // Redirected cleanly to /login with saved destination
    await waitFor(() => {
      expect(screen.getByTestId('location-probe')).toHaveTextContent('/login');
    });
    expect(screen.queryByText('/members/pat_b/history?page=2')).not.toBeInTheDocument();

    // Wrong password shows error & keeps username in input without navigating
    await user.type(screen.getByLabelText('Tên đăng nhập'), 'bo_an');
    await user.type(screen.getByLabelText('Mật khẩu'), 'sai-roi');
    await user.click(screen.getByRole('button', { name: /Đăng nhập tài khoản/ }));

    expect(await screen.findByText('Sai tên đăng nhập hoặc mật khẩu.')).toBeInTheDocument();
    expect(screen.getByLabelText('Tên đăng nhập')).toHaveValue('bo_an');
    expect(screen.getByTestId('location-probe')).toHaveTextContent('/login');
    expect(localStorage.length).toBe(0);

    // Valid password logs in and redirects back to the exact deep route
    await user.clear(screen.getByLabelText('Mật khẩu'));
    await user.type(screen.getByLabelText('Mật khẩu'), 'matkhau-dung');
    await user.click(screen.getByRole('button', { name: /Đăng nhập tài khoản/ }));

    await waitFor(() => {
      expect(screen.getByTestId('location-probe')).toHaveTextContent('/members/pat_b/history?page=2');
    });
    expect(screen.getAllByText(/Trần Ngọc Mai/).length).toBeGreaterThan(0);
  });

  it('hides admin deletion approval from operator and exposes it strictly for admin', async () => {
    const user = userEvent.setup();
    let role = 'operator';

    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: false,
          csrf: `csrf_${role}`,
          context: { site_id: 'site_1', login: `user_${role}`, role },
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
      if (url === '/api/devices') return jsonResponse({ devices: [] });
      throw new Error(`Unexpected URL: ${url}`);
    });

    const qc1 = createAppQueryClient();
    const { unmount } = render(
      <AppProviders queryClient={qc1} client={createApiClient({ fetchImpl: fetchMock })} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/privacy']}>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    expect(await screen.findByText('Operator')).toBeInTheDocument();
    await user.click(await screen.findByRole('button', { name: 'Gửi yêu cầu xóa' }));
    await user.keyboard('{Escape}');
    expect(screen.queryByText('Phê duyệt xóa hồ sơ (Admin)')).not.toBeInTheDocument();
    expect(screen.queryByText('Chỉ admin')).not.toBeInTheDocument();
    unmount();

    // Now render as admin -> admin deletion panel appears
    role = 'admin';
    render(
      <AppProviders queryClient={createAppQueryClient()} client={createApiClient({ fetchImpl: fetchMock })} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/privacy']}>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    expect(await screen.findByText('Admin')).toBeInTheDocument();
    expect(await screen.findByText('Chỉ admin')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Phê duyệt xóa hồ sơ (Admin)' })).toBeInTheDocument();
  });

  it('wipes sensitive form notes and scoped cache on 401 session revocation and redirects cleanly to /login', async () => {
    const user = userEvent.setup();
    let expired = false;

    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false });
      if (url === '/api/session') {
        if (expired) return jsonResponse({ error: 'revoked' }, 401);
        return jsonResponse({
          demo: true,
          csrf: 'csrf_active_1',
          context: { site_id: 'site_demo', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/demo') {
        expired = false;
        return jsonResponse({
          demo: true,
          csrf: 'csrf_active_2',
          context: { site_id: 'site_demo', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [{ _id: 'pat_s1', display_name: 'Hồ sơ nhạy cảm A', version: 1 }],
        });
      }
      if (url === '/api/family/pat_s1/history') {
        return jsonResponse({ patient_id: 'pat_s1', visits: [], results: [] });
      }
      if (url === '/api/visits?patient_id=pat_s1') {
        return jsonResponse({ visits: [] });
      }
      if (url === '/api/devices') return jsonResponse({ devices: [] });
      throw new Error(`Unexpected URL: ${url}`);
    });

    const qc = createAppQueryClient();
    const client = createApiClient({ fetchImpl: fetchMock });

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/tracking']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    const note = await screen.findByLabelText(/Mục đích/);
    await user.clear(note);
    await user.type(note, 'Triệu chứng riêng tư cần xóa khi hết phiên');

    // Simulate server session revocation -> check session in dialog
    expired = true;
    await user.click(screen.getByRole('button', { name: /^Tài khoản:/ }));
    await user.click(await screen.findByRole('button', { name: 'Kiểm tra lại phiên' }));

    await waitFor(() => {
      expect(screen.getByTestId('location-probe')).toHaveTextContent('/login');
    });
    expect(screen.getByText(/Phiên đã hết hạn hoặc bị thu hồi/)).toBeInTheDocument();
    expect(screen.queryByText('Hồ sơ nhạy cảm A')).not.toBeInTheDocument();
    expect(qc.getQueryData(['scope'])).toBeUndefined();

    // Sign back in via demo -> previous sensitive tracking note is completely wiped!
    await user.click(screen.getByRole('button', { name: 'Mở bản minh họa gia đình' }));
    const freshNote = await screen.findByLabelText(/Mục đích/);
    expect(freshNote).toHaveValue('Đo định kỳ');
  });
});
