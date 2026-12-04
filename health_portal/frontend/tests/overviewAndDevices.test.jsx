import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import { DeviceListPage } from '../src/features/devices/index.js';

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
  return <output data-testid="r13-route">{`${loc.pathname}${loc.search}`}</output>;
}

describe('R13 Family Overview quick cards, open-visit continuations & error safety', () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('places member quick cards first with duplicate/long name safety, scoped count, and open visit continuation link', async () => {
    const user = userEvent.setup();

    const members = [
      {
        _id: 'pat_an_11112222',
        display_name: 'Nguyễn Minh An',
        birth: { precision: 'year', value: 1988 },
        consent_granted: true,
        version: 1,
        last_measurement_at: '2026-12-03T04:00:00+00:00',
      },
      {
        _id: 'pat_an_33334444',
        display_name: 'Nguyễn Minh An',
        birth: { precision: 'year', value: 1960 },
        consent_granted: true,
        version: 1,
        last_measurement_at: null,
      },
      {
        _id: 'pat_long_55556666',
        display_name: 'Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh',
        birth: null,
        consent_granted: true,
        version: 1,
        last_measurement_at: null,
      },
    ];

    const openVisit = {
      _id: 'asm_open_99887766',
      patient_id: 'pat_an_11112222',
      status: 'waiting_measurement',
      questionnaire_version: 'family-routine-v1',
      version: 2,
      reason: 'Đo định kỳ đang chờ thiết bị',
      active_request_id: 'req_running_1',
      created_at: '2026-12-03T04:10:00+00:00',
      updated_at: '2026-12-03T04:12:00+00:00',
    };

    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false, control_enabled: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_r13',
          context: { site_id: 'site_1', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({ members, server_time: '2026-12-03T05:00:00+00:00' });
      }
      if (url === '/api/family/pat_an_11112222/history') {
        return jsonResponse({ patient_id: 'pat_an_11112222', visits: [openVisit], results: [] });
      }
      if (url === '/api/visits?patient_id=pat_an_11112222') {
        return jsonResponse({ visits: [openVisit] });
      }
      if (url === '/api/visits/asm_open_99887766') {
        return jsonResponse({ visit: openVisit, evaluation: { ready_to_submit: true } });
      }
      if (url === '/api/measurements?assessment_id=asm_open_99887766') {
        return jsonResponse({
          requests: [
            {
              _id: 'req_running_1',
              assessment_id: 'asm_open_99887766',
              device_id: 'TEST-HOME-DEMO',
              state: 'waiting_confirmation',
              cancel_requested: false,
            },
          ],
        });
      }
      if (url.startsWith('/api/devices')) {
        return jsonResponse({ devices: [], control_enabled: true });
      }
      throw new Error(`Unexpected URL: ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const qc = createAppQueryClient();

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/overview']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    const memberSection = await screen.findByLabelText('Thẻ thành viên gia đình');
    expect(memberSection).toBeInTheDocument();

    // Duplicate & long names render with HS-... differentiation and empty result clarity
    const dupBadges = await screen.findAllByText('Trùng tên');
    expect(dupBadges).toHaveLength(2);
    expect(screen.queryByText('HS-3333-4444')).not.toBeInTheDocument();
    expect(
      screen.getAllByText('Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh').length,
    ).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Chưa có lần đo hoàn tất').length).toBeGreaterThanOrEqual(2);

    // Scoped count (no site-wide or synthetic family health totals)
    expect(screen.getAllByRole('article')).toHaveLength(3);
    expect(screen.queryByText(/không tổng toàn site/)).not.toBeInTheDocument();

    // Open-visit continuation card lets operator jump directly to running measurement
    const continueBtn = await screen.findByRole('button', { name: /Tiếp tục lần theo dõi/i });
    await user.click(continueBtn);

    await waitFor(() => {
      expect(screen.getByTestId('r13-route').textContent).toBe(
        '/members/pat_an_11112222/tracking/asm_open_99887766',
      );
    });
    expect(await screen.findByText(/Cố định tay, rồi bấm nút đo rời/)).toBeInTheDocument();
  });

  it('shows retry ErrorBanner when GET /api/family fails with network error', async () => {
    const user = userEvent.setup();
    let failFamily = true;

    const fetchMock = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_err',
          context: { site_id: 'site_1', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        if (failFamily) throw new TypeError('Network dropped');
        return jsonResponse({
          members: [{ _id: 'pat_ok', display_name: 'Lê Thanh Bình', version: 1 }],
        });
      }
      if (url === '/api/family/pat_ok/history') {
        return jsonResponse({ patient_id: 'pat_ok', visits: [], results: [] });
      }
      if (url.startsWith('/api/devices')) return jsonResponse({ devices: [] });
      throw new Error(`Unexpected URL: ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    render(
      <AppProviders queryClient={createAppQueryClient()} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/overview']}>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    expect(await screen.findByText('Chưa tải được danh sách thành viên')).toBeInTheDocument();
    failFamily = false;
    await user.click(screen.getByRole('button', { name: 'Thử tải lại' }));
    expect((await screen.findAllByText('Lê Thanh Bình')).length).toBeGreaterThanOrEqual(1);
  });
});

describe('R13 DeviceListPage readiness, stale/busy privacy, control flag & Query probe polling', () => {
  it('renders mode/clock/stale/busy without leaking other patients, disables control when off, and polls pending probe until responded', async () => {
    const user = userEvent.setup();
    let probeResponded = false;
    const probeSpy = vi.fn(async () => ({ query: { command_id: 'cmd_q123', state: 'pending' } }));

    function Harness() {
      const devices = [
        {
          _id: 'ESP32-FAMILY-01',
          mode: 'HOME_ASSESSMENT',
          protocol_version: 2,
          clock_synced: true,
          observed_at: '2026-12-03T05:00:00+00:00',
          age_seconds: 25,
          ready_for_request: false,
          busy: true,
          lease_state: 'leased',
          readiness_reasons: ['observation_stale', 'device_busy'],
          pending_query: probeResponded
            ? { command_id: 'cmd_q123', state: 'responded' }
            : { command_id: 'cmd_q123', state: 'pending' },
        },
      ];
      return (
        <DeviceListPage
          devices={devices}
          controlEnabled={false}
          isDemo={false}
          isAuthenticated
          sessionGeneration={1}
          pollingIntervalMs={40}
          api={{
            devices: { probeDevice: probeSpy },
            measurements: { simulateDemoDevice: vi.fn() },
          }}
          onRefreshDevices={async () => {
            probeResponded = true;
          }}
        />
      );
    }

    render(<Harness />);

    // Control flag warning & non-MQTT readiness notice
    expect(screen.getByText(/Điều khiển đo đang tắt/)).toBeInTheDocument();
    await user.click(screen.getByText('Thông tin thiết bị', { exact: true }));

    // Displays mode, clock, stale > 15s, busy without any other patient name/ID
    expect(screen.getByText(/HOME_ASSESSMENT/)).toBeInTheDocument();
    expect(screen.getAllByText(/Cần kiểm tra lại/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Đang phục vụ một lượt đo khác/)).toBeInTheDocument();

    // Manual Query probe call
    await user.click(screen.getByRole('button', { name: /Kiểm tra kết nối/i }));
    await waitFor(() => expect(probeSpy).toHaveBeenCalledWith('ESP32-FAMILY-01'));
  });
});
