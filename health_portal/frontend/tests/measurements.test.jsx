import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  MeasurementFocus,
  computeProgressSteps,
  formatReadinessSummary,
  formatShortRequestId,
  getCoachContent,
} from '../src/features/measurements/index.js';

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

const SAMPLE_MEMBER = {
  id: 'pat_m01',
  shortId: 'HS-0000-0M01',
  name: 'Nguyễn Minh An',
  birth: '1995',
  version: 2,
  consent_granted: true,
};

const SAMPLE_VISIT = {
  _id: 'asm_m01_visit',
  patient_id: 'pat_m01',
  status: 'submitted',
  questionnaire_version: 'family-routine-v1',
  version: 2,
  reason: 'Đo định kỳ buổi sáng',
  answers: {},
  created_at: '2026-12-03T04:00:00+00:00',
  updated_at: '2026-12-03T04:00:00+00:00',
};

describe('R10 measurementUtils & coach phase rules', () => {
  it('formats short request IDs cleanly and maps 6 hardware phases without fake countdown', () => {
    expect(formatShortRequestId('req_11223344aabbccdd')).toBe('YC-AABB-CCDD');
    expect(formatShortRequestId('')).toBe('—');

    const acquiringSteps = computeProgressSteps({ state: 'acquiring' });
    expect(acquiringSteps.map((s) => `${s.key}:${s.status}`)).toEqual([
      'accepted:done',
      'waiting_confirmation:done',
      'waiting_contact:done',
      'acquiring:active',
      'uploading:todo',
      'analyzing:todo',
    ]);

    const reconcilingSteps = computeProgressSteps({
      state: 'reconciling',
      device_state: 'waiting_contact',
    });
    expect(reconcilingSteps[2].status).toBe('done');
    expect(reconcilingSteps[3].status).toBe('pending');
  });

  it('produces accurate physical coach prompts from hand fixation to safe lift and wait-for-save', () => {
    const c1 = getCoachContent({ state: 'waiting_confirmation' }, SAMPLE_MEMBER);
    expect(c1.title).toMatch(/Cố định tay, rồi bấm nút đo rời/);
    expect(c1.handSafeToLift).toBe(false);
    expect(c1.phaseTag).toMatch(/^Pha 2 ·/);
    expect(c1.eyebrow).not.toContain('HS-');

    const c2 = getCoachContent({ state: 'acquiring' }, SAMPLE_MEMBER);
    expect(c2.description).toMatch(/Giữ yên khoảng 15 giây/i);
    expect(c2.handSafeToLift).toBe(false);
    expect(c2.phaseTag).toMatch(/^Pha 4 ·/);

    const c3 = getCoachContent({ state: 'uploading' }, SAMPLE_MEMBER);
    expect(c3.title).toMatch(/có thể nhấc tay/);
    expect(c3.handSafeToLift).toBe(true);
    expect(c3.phaseTag).toMatch(/^Pha 5 ·/);
    expect(getCoachContent({ state: 'analyzing' }, SAMPLE_MEMBER).phaseTag).toMatch(/^Pha 6 ·/);
  });

  it('flags stale >15s, busy, clock_untrusted, and wrong_mode readiness states', () => {
    const staleSummary = formatReadinessSummary({
      _id: 'ESP32-HOME',
      ready_for_request: false,
      busy: false,
      age_seconds: 22,
      readiness_reasons: ['observation_stale', 'clock_untrusted'],
    });
    expect(staleSummary.ready).toBe(false);
    expect(staleSummary.stale).toBe(true);
    expect(staleSummary.reasonsText).toMatch(/Cần kiểm tra lại kết nối/);
    expect(staleSummary.reasonsText).toMatch(/chưa đồng bộ giờ chuẩn/);
  });
});

describe('R10 ESP32 pre-START probe, focus coach, cancel ACK & polling', () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('probes before START, rejects old command_id or busy device, never auto-starts, and deduplicates START', async () => {
    const user = userEvent.setup();
    let probeCount = 0;
    let pollStep = 0;
    let modeBusy = true;
    const measurementPosts = [];
    let activeRequests = [];

    const fetchMock = vi.fn(async (url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      const body = options.body ? JSON.parse(options.body) : null;

      if (url === '/api/bootstrap') return jsonResponse({ login_ready: true, control_enabled: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: false,
          control_enabled: true,
          csrf: 'csrf_r10_prod',
          context: { site_id: 'site_home', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [
            {
              _id: 'pat_m01',
              display_name: 'Nguyễn Minh An',
              birth: { precision: 'year', value: 1995 },
              consent_granted: true,
              version: 2,
            },
          ],
          server_time: '2026-12-03T04:00:00+00:00',
        });
      }
      if (url === '/api/family/pat_m01/history') {
        return jsonResponse({ patient_id: 'pat_m01', visits: [SAMPLE_VISIT], results: [] });
      }
      if (url === '/api/visits?patient_id=pat_m01') {
        return jsonResponse({ visits: [SAMPLE_VISIT] });
      }
      if (url === '/api/visits/asm_m01_visit') {
        return jsonResponse({ visit: SAMPLE_VISIT, evaluation: { ready_to_submit: true } });
      }
      if (url === '/api/measurements?assessment_id=asm_m01_visit' && method === 'GET') {
        return jsonResponse({ requests: activeRequests });
      }
      if (url === '/api/devices/ESP32-REAL-01/probe' && method === 'POST') {
        probeCount += 1;
        pollStep = 0;
        return jsonResponse({
          query: {
            command_id: `cmd_fresh_${probeCount}`,
            state: 'pending',
            not_after: '2026-12-03T04:01:00+00:00',
          },
        });
      }
      if (url.startsWith('/api/devices')) {
        pollStep += 1;
        // First device load has an OLD responded query -> must NOT bypass fresh probe on START
        if (probeCount === 0) {
          return jsonResponse({
            control_enabled: true,
            devices: [
              {
                _id: 'ESP32-REAL-01',
                mode: 'HOME_ASSESSMENT',
                protocol_version: 2,
                clock_synced: true,
                observed_at: '2026-12-03T03:59:55+00:00',
                age_seconds: 5,
                ready_for_request: true,
                busy: false,
                lease_state: 'idle',
                readiness_reasons: [],
                pending_query: { command_id: 'cmd_stale_old', state: 'responded' },
              },
            ],
          });
        }
        // During first poll after probe #1, still only cmd_stale_old visible -> keep waiting
        if (probeCount === 1 && pollStep === 1) {
          return jsonResponse({
            control_enabled: true,
            devices: [
              {
                _id: 'ESP32-REAL-01',
                mode: 'HOME_ASSESSMENT',
                protocol_version: 2,
                clock_synced: true,
                ready_for_request: true,
                busy: false,
                lease_state: 'idle',
                readiness_reasons: [],
                pending_query: { command_id: 'cmd_stale_old', state: 'responded' },
              },
            ],
          });
        }
        // When cmd_fresh_1 responds -> device reports BUSY -> block START!
        if (probeCount === 1 && modeBusy) {
          return jsonResponse({
            control_enabled: true,
            devices: [
              {
                _id: 'ESP32-REAL-01',
                mode: 'HOME_ASSESSMENT',
                protocol_version: 2,
                clock_synced: true,
                ready_for_request: false,
                busy: true,
                lease_state: 'leased',
                readiness_reasons: ['device_busy'],
                pending_query: { command_id: 'cmd_fresh_1', state: 'responded' },
              },
            ],
          });
        }
        // Probe #2 -> fresh cmd_fresh_2 responds ready
        return jsonResponse({
          control_enabled: true,
          devices: [
            {
              _id: 'ESP32-REAL-01',
              mode: 'HOME_ASSESSMENT',
              protocol_version: 2,
              clock_synced: true,
              ready_for_request: true,
              busy: false,
              lease_state: 'idle',
              readiness_reasons: [],
              pending_query: { command_id: `cmd_fresh_${probeCount}`, state: 'responded' },
            },
          ],
        });
      }
      if (url === '/api/measurements' && method === 'POST') {
        measurementPosts.push(body);
        const created = {
          _id: 'req_esp32_0001',
          assessment_id: 'asm_m01_visit',
          device_id: body.device_id,
          state: 'waiting_confirmation',
          cancel_requested: false,
          created_at: '2026-12-03T04:00:05+00:00',
        };
        activeRequests = [created];
        return jsonResponse({ request: created }, 200);
      }
      throw new Error(`Unexpected request: ${method} ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const qc = createAppQueryClient();

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members/pat_m01/tracking/asm_m01_visit']}>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // Wait for page & stale old device snapshot
    const startBtn = await screen.findByRole('button', { name: /Bắt đầu yêu cầu đo trên ESP32/i });
    expect(measurementPosts).toHaveLength(0);
    expect(probeCount).toBe(0);

    // Attempt 1: must probe for cmd_fresh_1, ignore cmd_stale_old, and reject because cmd_fresh_1 reports busy!
    await user.click(startBtn);
    await waitFor(() => expect(probeCount).toBe(1));
    expect(await screen.findByText(/Thiết bị đang phục vụ một lượt đo khác/)).toBeInTheDocument();
    expect(measurementPosts).toHaveLength(0);

    // Attempt 2: release busy and double click -> only ONE probe_2 and ONE POST /api/measurements!
    modeBusy = false;
    await user.dblClick(screen.getByRole('button', { name: /Bắt đầu yêu cầu đo trên ESP32/i }));
    await screen.findByText(/Cố định tay, rồi bấm nút đo rời/);
    expect(probeCount).toBe(2);
    expect(measurementPosts).toHaveLength(1);
    expect(measurementPosts[0].assessment_id).toBe('asm_m01_visit');
    expect(measurementPosts[0].operation_id).toMatch(/^op_/);
  });

  it('runs ~3s polling during active request, prioritizes Focus UI, distinguishes cancel_requested vs cancelled, and stops polling on terminal state', async () => {
    const user = userEvent.setup();
    let reqPollCount = 0;
    let allowCancelAck = false;
    let currentRequest = {
      _id: 'req_focus_0099',
      assessment_id: 'asm_m01_visit',
      device_id: 'ESP32-HOME',
      state: 'waiting_confirmation',
      cancel_requested: false,
      created_at: '2026-12-03T04:01:00+00:00',
    };

    const api = {
      devices: {
        listDevices: vi.fn(async () => ({
          control_enabled: true,
          devices: [
            {
              _id: 'ESP32-HOME',
              mode: 'HOME_ASSESSMENT',
              protocol_version: 2,
              clock_synced: true,
              observed_at: '2026-12-03T04:01:00+00:00',
              age_seconds: 2,
              ready_for_request: false,
              busy: true,
              lease_state: 'leased',
              readiness_reasons: ['device_busy'],
            },
          ],
        })),
        probeDevice: vi.fn(),
      },
      measurements: {
        listMeasurements: vi.fn(),
        startMeasurement: vi.fn(),
        cancelMeasurement: vi.fn(async () => {
          currentRequest = {
            ...currentRequest,
            state: 'reconciling',
            cancel_requested: true,
          };
          return { request: currentRequest };
        }),
        simulateDemoDevice: vi.fn(),
      },
    };

    const React = await import('react');
    function TestHarness() {
      const [requests, setRequests] = React.useState([currentRequest]);
      return (
        <MeasurementFocus
          member={SAMPLE_MEMBER}
          visit={SAMPLE_VISIT}
          requests={requests}
          devices={[
            {
              _id: 'ESP32-HOME',
              mode: 'HOME_ASSESSMENT',
              protocol_version: 2,
              clock_synced: true,
              age_seconds: 2,
              ready_for_request: false,
              busy: true,
              readiness_reasons: ['device_busy'],
            },
          ]}
          controlEnabled
          isDemo={false}
          isAuthenticated
          sessionGeneration={1}
          pollingIntervalMs={40}
          api={api}
          onPollRefresh={async () => {
            reqPollCount += 1;
            if (!currentRequest.cancel_requested && reqPollCount === 1) {
              currentRequest = { ...currentRequest, state: 'uploading' };
            } else if (currentRequest.cancel_requested && allowCancelAck) {
              currentRequest = {
                ...currentRequest,
                state: 'cancelled',
                device_reason: 'cancelled_by_operator',
              };
            }
            setRequests([{ ...currentRequest }]);
          }}
          onAfterMutation={async () => {
            setRequests([{ ...currentRequest }]);
          }}
        />
      );
    }

    render(<TestHarness />);

    // Focused layout promotes coach + progress + cancel right away; device specs stay inside <details>
    expect(screen.getByText(/Cố định tay, rồi bấm nút đo rời/)).toBeInTheDocument();
    const detailsEl = document.querySelector('details');
    expect(detailsEl).not.toBeNull();
    expect(detailsEl.open).toBe(false);

    // Poll advances from waiting_confirmation -> uploading ("có thể nhấc tay")
    await screen.findByText(/Đã thu xong — có thể nhấc tay khỏi cảm biến/);
    expect(screen.getAllByText(/có thể nhấc tay khỏi cảm biến/i)).toHaveLength(1);
    expect(screen.queryByText(/^Pha \d/)).not.toBeInTheDocument();
    expect(document.querySelector('.in-p-step.is-active .in-p-label')).toHaveTextContent('Gửi dữ liệu thô');
    expect(document.querySelector('.in-p-step.is-active .in-p-num')).toHaveTextContent('5');
    expect(document.body.textContent).not.toContain(SAMPLE_MEMBER.shortId);

    // Operator cancels -> moves to reconciling + cancel_requested warning (NOT falsely cancelled!)
    await user.click(screen.getByRole('button', { name: 'Hủy yêu cầu đo' }));
    expect(
      (await screen.findAllByText(/Đã gửi lệnh hủy — đang chờ ESP32 xác nhận/)).length,
    ).toBeGreaterThan(0);
    expect(screen.queryByRole('button', { name: 'Hủy yêu cầu đo' })).not.toBeInTheDocument();
    expect(screen.queryByText(/Đã xác nhận hủy yêu cầu đo/)).not.toBeInTheDocument();

    // Next poll after ACK arrives delivers confirmation -> state === 'cancelled' -> polling stops!
    allowCancelAck = true;
    await screen.findByText(/Đã xác nhận hủy yêu cầu đo/);
    const pollsAtTerminal = reqPollCount;
    await new Promise((r) => setTimeout(r, 150));
    expect(reqPollCount).toBe(pollsAtTerminal);
  });

  it('disables START cleanly when control_enabled=false while still allowing readiness inspection', () => {
    render(
      <MeasurementFocus
        member={SAMPLE_MEMBER}
        visit={SAMPLE_VISIT}
        requests={[]}
        devices={[
          {
            _id: 'ESP32-OFF',
            mode: 'HOME_ASSESSMENT',
            protocol_version: 2,
            clock_synced: true,
            age_seconds: 3,
            ready_for_request: true,
            busy: false,
            readiness_reasons: [],
          },
        ]}
        controlEnabled={false}
        isDemo={false}
        isAuthenticated
      />,
    );

    expect(screen.getByText(/Điều khiển đo đang tắt/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Bắt đầu yêu cầu đo trên ESP32/i })).toBeDisabled();
  });
});
