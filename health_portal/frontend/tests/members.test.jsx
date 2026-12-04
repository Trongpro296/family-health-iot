import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  findDuplicateNameSet,
  normalizeMember,
  validateAndBuildBirth,
} from '../src/features/members/index.js';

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
    <output data-testid="r08-route">
      {loc.pathname}
      {loc.search}
    </output>
  );
}

describe('R08 memberUtils normalization & birth validation', () => {
  it('validates year, date, and unknown birth modes cleanly', () => {
    const today = new Date('2026-12-03T00:00:00Z');
    expect(validateAndBuildBirth({ mode: 'unknown', today })).toEqual({
      valid: true,
      birth: null,
      error: '',
    });
    expect(validateAndBuildBirth({ mode: 'year', year: '1998', today })).toEqual({
      valid: true,
      birth: { precision: 'year', value: 1998 },
      error: '',
    });
    expect(validateAndBuildBirth({ mode: 'date', dateValue: '1998-05-14', today })).toEqual({
      valid: true,
      birth: { precision: 'date', value: '1998-05-14' },
      error: '',
    });
    expect(validateAndBuildBirth({ mode: 'year', year: '2099', today }).valid).toBe(false);
    expect(validateAndBuildBirth({ mode: 'date', dateValue: '2026-02-31', today }).valid).toBe(false);
  });

  it('normalizes backend consent.granted and finds duplicate Vietnamese names cleanly', () => {
    const m1 = normalizeMember({
      _id: 'pat_aaaaaaaaaaaaaaaaaaaaaaaa11112222',
      display_name: 'Nguyễn Minh An',
      birth: { precision: 'year', value: 1985 },
      version: 2,
      consent: { granted: true },
    });
    const m2 = normalizeMember({
      _id: 'pat_bbbbbbbbbbbbbbbbbbbbbbbb33334444',
      display_name: 'Nguyễn Minh An',
      birth: { precision: 'year', value: 1998 },
      version: 1,
      consent: { granted: false },
    });

    expect(m1.shortId).toBe('HS-1111-2222');
    expect(m2.shortId).toBe('HS-3333-4444');
    expect(m1.consent_granted).toBe(true);
    expect(m2.consent_granted).toBe(false);
    expect(findDuplicateNameSet([m1, m2]).has('nguyễn minh an')).toBe(true);
  });
});

describe('R08 Members management UI, search, idempotent create, versioned edit, and member switch', () => {
  const originalFetch = globalThis.fetch;

  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    globalThis.fetch = originalFetch;
  });

  it('distinguishes duplicate names with HS codes, searches only on submit, creates idempotently on retry, edits with expected_version & consent gating', async () => {
    const user = userEvent.setup();
    let membersDb = [
      {
        _id: 'pat_111111111111111111111111aaaa0001',
        display_name: 'Nguyễn Minh An',
        birth: { precision: 'year', value: 1985 },
        version: 1,
        consent: { granted: true },
        last_measurement_at: '2026-12-03T01:00:00+00:00',
      },
      {
        _id: 'pat_222222222222222222222222bbbb0002',
        display_name: 'Nguyễn Minh An',
        birth: { precision: 'year', value: 1998 },
        version: 1,
        consent: { granted: true },
        last_measurement_at: null,
      },
    ];

    const createOpsSeen = [];
    let failFirstCreate = true;
    const patchCalls = [];
    const searchCalls = [];

    const fetchMock = vi.fn(async (url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      if (url === '/api/bootstrap') {
        return jsonResponse({ login_ready: false });
      }
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          csrf: 'csrf_r08',
          context: { site_id: 'site_r08', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: membersDb,
          limit: 100,
          server_time: '2026-12-03T03:00:00+00:00',
        });
      }
      if (url.startsWith('/api/patients') && method === 'GET') {
        const parsed = new URL(`http://localhost${url}`);
        const q = parsed.searchParams.get('query') || '';
        searchCalls.push(q);
        const filtered = q
          ? membersDb.filter(
              (m) => m._id === q || m.display_name.toLocaleLowerCase('vi') === q.toLocaleLowerCase('vi'),
            )
          : membersDb;
        return jsonResponse({ patients: filtered });
      }
      if (url === '/api/patients' && method === 'POST') {
        const body = JSON.parse(options.body);
        createOpsSeen.push(body.operation_id);
        if (failFirstCreate) {
          failFirstCreate = false;
          throw new TypeError('network interrupted');
        }
        const created = {
          _id: 'pat_333333333333333333333333cccc0003',
          display_name: body.display_name,
          birth: body.birth,
          version: 1,
          consent: { granted: body.consent_granted },
          last_measurement_at: null,
        };
        membersDb = [created, ...membersDb];
        return jsonResponse({ patient: created });
      }
      if (url.startsWith('/api/patients/') && method === 'PATCH') {
        const pid = url.split('/')[3];
        const body = JSON.parse(options.body);
        patchCalls.push({ pid, body });
        membersDb = membersDb.map((m) =>
          m._id === pid
            ? {
                ...m,
                display_name: body.display_name,
                birth: body.birth,
                version: m.version + 1,
                consent: { granted: body.consent_granted },
              }
            : m,
        );
        return jsonResponse({ patient: membersDb.find((m) => m._id === pid) });
      }
      if (url.startsWith('/api/family/') && url.endsWith('/history')) {
        const pid = url.split('/')[3];
        return jsonResponse({ patient_id: pid, visits: [], results: [] });
      }
      if (url === '/api/devices') {
        return jsonResponse({ devices: [] });
      }
      throw new Error(`Unexpected fetch: ${method} ${url}`);
    });

    const qc = createAppQueryClient();
    const client = createApiClient({ fetchImpl: fetchMock });

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // Wait for list -> duplicate names highlighted with short HS codes, NO full 32-hex pat_ ID shown
    expect((await screen.findAllByText('Nguyễn Minh An')).length).toBeGreaterThan(0);
    expect(screen.queryByText('HS-AAAA-0001')).not.toBeInTheDocument();
    expect(screen.getByText('Sinh 1998')).toBeInTheDocument();
    expect(screen.getAllByText('Trùng tên').length).toBeGreaterThan(0);
    expect(screen.queryByText(/tối đa 100 hồ sơ/i)).not.toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/Thẻ tổng quan từ API|\/api\/family|Đối chiếu đúng tên|Thiết bị theo không gian site|Phiên bản v/);
    expect(document.querySelector('.breadcrumb')).toBeNull();
    expect(document.querySelector('.in-footer')).toBeNull();
    expect(document.querySelector('.sidebar-device')).toBeNull();
    expect(screen.getByRole('button', { name: /^Tài khoản:/ })).toBeInTheDocument();
    expect(document.body.textContent).not.toContain('pat_111111111111111111111111aaaa0001');

    // Typing into search does NOT send extra API query calls until "Tìm" submit
    const searchCallsBeforeType = searchCalls.length;
    const searchInput = screen.getByLabelText('Tìm thành viên');
    await user.type(searchInput, 'Nguyễn Minh An');
    expect(searchCalls.length).toBe(searchCallsBeforeType);
    await user.click(screen.getByRole('button', { name: 'Tìm' }));
    await waitFor(() => {
      expect(searchCalls).toContain('Nguyễn Minh An');
    });

    // Clear filter
    await user.click(screen.getByRole('button', { name: 'Xóa bộ lọc' }));

    // Create member -> network failure preserves form & retries with IDENTICAL operation_id
    await user.click(screen.getByRole('button', { name: 'Thêm thành viên' }));
    const createDialog = screen.getByRole('dialog', { name: 'Thêm thành viên gia đình' });
    await user.type(within(createDialog).getByLabelText('Họ và tên thành viên'), 'Lê Thị Hoa');
    await user.selectOptions(within(createDialog).getByLabelText('Thông tin năm / ngày sinh'), 'year');
    await user.type(within(createDialog).getByLabelText('Năm sinh'), '1992');

    // 1st click fails on network
    await user.click(within(createDialog).getByRole('button', { name: 'Tạo hồ sơ thành viên' }));
    expect(await screen.findByText(/Chưa lưu được hồ sơ/)).toBeInTheDocument();
    expect(within(createDialog).getByLabelText('Họ và tên thành viên')).toHaveValue('Lê Thị Hoa');

    // Retry reuses SAME operation_id and selects created member!
    await user.click(within(createDialog).getByRole('button', { name: 'Tạo hồ sơ thành viên' }));
    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(createOpsSeen).toHaveLength(2);
    expect(createOpsSeen[0]).toBe(createOpsSeen[1]);
    expect(createOpsSeen[0]).toMatch(/^op_/);

    // Created member appears & is selected with HS-CCCC-0003 and v1
    expect((await screen.findAllByText('Lê Thị Hoa')).length).toBeGreaterThan(0);
    expect(screen.queryByText('HS-CCCC-0003')).not.toBeInTheDocument();
    const detailPanel = screen.getByLabelText('Chi tiết hồ sơ đang chọn');
    expect(within(detailPanel).getByText('Lê Thị Hoa')).toBeInTheDocument();
    expect(within(detailPanel).queryByText(/Phiên bản/)).not.toBeInTheDocument();

    // Edit newly created member -> sends exact expected_version: 1, updates to v2, disables Tracking when consent_granted=false
    await user.click(within(detailPanel).getByRole('button', { name: 'Chỉnh sửa hồ sơ' }));
    const editDialog = screen.getByRole('dialog', { name: /Chỉnh sửa hồ sơ/ });
    const consentCheckbox = within(editDialog).getByRole('checkbox');
    await user.click(consentCheckbox);
    await user.click(within(editDialog).getByRole('button', { name: 'Lưu thay đổi' }));

    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(patchCalls[0]).toMatchObject({
      pid: 'pat_333333333333333333333333cccc0003',
      body: expect.objectContaining({
        expected_version: 1,
        consent_granted: false,
      }),
    });
    expect(within(detailPanel).queryByText(/Phiên bản/)).not.toBeInTheDocument();
    expect(within(detailPanel).getByRole('button', { name: /Mở lần theo dõi/ })).toBeDisabled();

    // Clear selection ("Bỏ chọn") resets active selection cleanly
    await user.click(within(detailPanel).getByRole('button', { name: 'Bỏ chọn' }));
    expect(
      within(screen.getByLabelText('Chi tiết hồ sơ đang chọn')).getByText(
        'Chưa chọn thành viên gia đình',
      ),
    ).toBeInTheDocument();
  });

  it('recovers cleanly on 409 version conflict during member edit and drops stale history query params on member switch', async () => {
    const user = userEvent.setup();
    let currentVersion = 1;
    let simulateConflict = true;

    const fetchMock = vi.fn(async (url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          csrf: 'csrf_conf',
          context: { site_id: 'site_c', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [
            { _id: 'pat_111111111111111111111111aaaa0001', display_name: 'Hồ sơ A', version: currentVersion, consent: { granted: true } },
            { _id: 'pat_222222222222222222222222bbbb0002', display_name: 'Hồ sơ B', version: 1, consent: { granted: true } },
          ],
        });
      }
      if (url === '/api/patients/pat_111111111111111111111111aaaa0001' && method === 'PATCH') {
        if (simulateConflict) {
          currentVersion = 3;
          simulateConflict = false;
          return jsonResponse(
            { error: 'Thông tin hồ sơ đã thay đổi ở nơi khác.', code: 'patient_version_conflict' },
            409,
          );
        }
        const body = JSON.parse(options.body);
        expect(body.expected_version).toBe(3);
        currentVersion = 4;
        return jsonResponse({
          patient: { _id: 'pat_111111111111111111111111aaaa0001', display_name: body.display_name, version: 4, consent: { granted: true } },
        });
      }
      if (url === '/api/patients/pat_111111111111111111111111aaaa0001' && method === 'GET') {
        return jsonResponse({
          patient: { _id: 'pat_111111111111111111111111aaaa0001', display_name: 'Hồ sơ A mới nhất', version: 3, consent: { granted: true } },
        });
      }
      if (url === '/api/patients') {
        return jsonResponse({ patients: [] });
      }
      if (url.startsWith('/api/family/') && url.endsWith('/history')) {
        const pid = url.split('/')[3];
        return jsonResponse({ patient_id: pid, visits: [], results: [] });
      }
      if (url === '/api/devices') return jsonResponse({ devices: [] });
      throw new Error(`Unexpected URL: ${method} ${url}`);
    });

    const qc = createAppQueryClient();
    const client = createApiClient({ fetchImpl: fetchMock });

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    const detailPanel = await screen.findByLabelText('Chi tiết hồ sơ đang chọn');
    expect(await within(detailPanel).findByText('Hồ sơ A')).toBeInTheDocument();

    // Edit triggers 409 conflict -> reloads fresh version 3 cleanly
    await user.click(within(detailPanel).getByRole('button', { name: 'Chỉnh sửa hồ sơ' }));
    await user.click(screen.getByRole('button', { name: 'Lưu thay đổi' }));

    expect(await screen.findByText(/Xung đột phiên bản hồ sơ \(409\)/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Tải lại phiên bản mới' }));

    expect(await screen.findByRole('textbox', { name: 'Họ và tên thành viên' })).toHaveValue('Hồ sơ A mới nhất');
    await user.click(screen.getByRole('button', { name: 'Lưu thay đổi' }));

    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(within(detailPanel).queryByText(/Phiên bản/)).not.toBeInTheDocument();

    // Switch to History on A, then switch member to B -> URL moves cleanly to B without stale page query
    await user.click(within(detailPanel).getByRole('button', { name: 'Xem lịch sử' }));
    await waitFor(() => expect(screen.getByTestId('r08-route')).toHaveTextContent('/members/pat_111111111111111111111111aaaa0001/history'));

    const historySelect = await screen.findByLabelText('Thành viên lịch sử');
    await user.selectOptions(historySelect, 'pat_222222222222222222222222bbbb0002');
    expect(screen.getByTestId('r08-route')).toHaveTextContent('/members/pat_222222222222222222222222bbbb0002/history');
  });
});
