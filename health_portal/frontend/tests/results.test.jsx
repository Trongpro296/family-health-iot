import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  JournalForm,
  deduplicateHistoryResults,
  filterHistoryByVnDateRange,
  getMetricReading,
  getDisplayableHistoryResults,
  paginateResults,
  toVnDateKey,
} from '../src/features/results/index.js';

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
  return <output data-testid="r11-route">{`${loc.pathname}${loc.search}`}</output>;
}

function makeHistoryResult(index, { day = '2026-12-03', validBpm = true, validTemp = true, tempMedian = null } = {}) {
  const hh = String(22 - index).padStart(2, '0');
  const isoUtc = `${day}T${hh}:00:00+07:00`;
  return {
    _id: `res_${String(index).padStart(4, '0')}`,
    assessment_id: `asm_${index <= 5 ? 'alpha' : 'beta'}`,
    patient_id: 'pat_r11',
    request_id: `req_${String(index).padStart(4, '0')}`,
    session_id: `demo-esp32-${String(index).padStart(3, '0')}`,
    computed_at: isoUtc,
    revision: 1,
    outcome: validBpm && validTemp ? 'usable' : 'partial',
    algorithm_version: 'algo-v2.1',
    metrics: {
      bpm: { value: validBpm ? 72 + index : 999, technical_valid: validBpm, unit: 'bpm' },
      spo2: { value: 98.0, technical_valid: true, unit: '%' },
      surface_temperature: { value: validTemp ? 35.12 : null, technical_valid: validTemp, unit: 'degC' },
    },
    quality: {
      temperature: {
        object: tempMedian
          ? { value: tempMedian, count: 4, stable: false }
          : { value: 35.12, count: 10, stable: true },
      },
    },
    rejection_reasons: validTemp ? [] : ['surface_temperature_missing_or_unstable'],
  };
}

describe('R11 resultsUtils unit rules (technical_valid, observed temp, UTC+7, pagination)', () => {
  it('enforces technical_valid on BPM/SpO2 and preserves unstable surface temp median with warning', () => {
    const partialRes = makeHistoryResult(1, { validBpm: false, validTemp: false, tempMedian: 34.45 });

    const bpm = getMetricReading(partialRes, 'bpm');
    expect(bpm.hasValue).toBe(false);
    expect(bpm.formatted).toBe('—'); // Never displays unverified numeric value 999

    const spo2 = getMetricReading(partialRes, 'spo2');
    expect(spo2.hasValue).toBe(true);
    expect(spo2.formatted).toBe('98.0');

    const temp = getMetricReading(partialRes, 'surface_temperature');
    expect(temp.hasValue).toBe(true);
    expect(temp.valid).toBe(false);
    expect(temp.observedMedian).toBe(true);
    expect(temp.count).toBe(4);
    expect(temp.formatted).toBe('34.45');
    expect(temp.noteText).toMatch(/Trung vị 4 lần đọc · Chưa đạt kiểm tra ổn định/);
  });

  it('computes exact page counts for 0/1/5/6/9/11 items and handles UTC+7 date boundaries', () => {
    expect(paginateResults([], 1).totalPages).toBe(1);
    expect(paginateResults([1], 1).totalPages).toBe(1);
    expect(paginateResults([1, 2, 3, 4, 5], 1).totalPages).toBe(1);
    expect(paginateResults([1, 2, 3, 4, 5, 6], 1).totalPages).toBe(2);
    expect(paginateResults(Array.from({ length: 9 }), 1).totalPages).toBe(2);
    const p11 = paginateResults(Array.from({ length: 11 }, (_, i) => i), 3);
    expect(p11.totalPages).toBe(3);
    expect(p11.items).toEqual([10]);

    // 2026-12-02T18:30:00Z is 2026-12-03 01:30 in UTC+7
    expect(toVnDateKey('2026-12-02T18:30:00+00:00')).toBe('2026-12-03');
    const filtered = filterHistoryByVnDateRange(
      [
        { computed_at: '2026-12-02T18:30:00+00:00' }, // Dec 03 VN
        { computed_at: '2026-12-01T10:00:00+07:00' }, // Dec 01 VN
      ],
      '2026-12-03',
      '2026-12-03',
    );
    expect(filtered).toHaveLength(1);
  });

  it('deduplicates multiple revisions per request_id keeping the highest revision', () => {
    const deduped = deduplicateHistoryResults([
      { _id: 'r_v1', request_id: 'req_x', revision: 1, computed_at: '2026-12-03T10:00:00+07:00' },
      { _id: 'r_v2', request_id: 'req_x', revision: 2, computed_at: '2026-12-03T10:00:05+07:00' },
    ]);
    expect(deduped).toHaveLength(1);
    expect(deduped[0]._id).toBe('r_v2');
  });

  it('excludes any displayed dash before pagination and never revives an older complete revision', () => {
    const complete = makeHistoryResult(1);
    const noPulse = makeHistoryResult(2, { validBpm: false });
    const noOxygen = makeHistoryResult(3);
    noOxygen.metrics.spo2.technical_valid = false;
    const noTemperature = makeHistoryResult(4);
    noTemperature.metrics.surface_temperature.value = null;
    noTemperature.quality.temperature.object = null;
    const observedTemperature = makeHistoryResult(5, { validTemp: false, tempMedian: 34.4 });
    expect(getDisplayableHistoryResults([complete, noPulse, noOxygen, noTemperature, observedTemperature]))
      .toEqual([complete, observedTemperature]);
    const replacement = { ...noOxygen, request_id: complete.request_id, revision: 2 };
    expect(getDisplayableHistoryResults([complete, replacement])).toEqual([]);
  });
});

describe('R11 MemberHistory pagination, date URL filter, scoped ResultDetail, and JournalForm', () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('paginates 11 member results across 3 pages, loads scoped visit/result on click without mixing visits, and drops out-of-range detail on date filter', async () => {
    const user = userEvent.setup();
    const rows = [
      makeHistoryResult(1, { day: '2026-12-03' }),
      makeHistoryResult(2, { day: '2026-12-03' }),
      makeHistoryResult(3, { day: '2026-12-03' }),
      makeHistoryResult(4, { day: '2026-12-03' }),
      makeHistoryResult(5, { day: '2026-12-03' }),
      makeHistoryResult(6, { day: '2026-12-01', validTemp: false, tempMedian: 34.33 }),
      makeHistoryResult(7, { day: '2026-12-01' }),
      makeHistoryResult(8, { day: '2026-12-01' }),
      makeHistoryResult(9, { day: '2026-12-01' }),
      makeHistoryResult(10, { day: '2026-12-01' }),
      makeHistoryResult(11, { day: '2026-12-01' }),
      makeHistoryResult(12, { day: '2026-12-03', validBpm: false }),
    ];

    const visits = [
      { _id: 'asm_alpha', patient_id: 'pat_r11', reason: 'Đo định kỳ gần đây', status: 'completed', version: 2 },
      { _id: 'asm_beta', patient_id: 'pat_r11', reason: 'Lượt đo ngày 01/12', status: 'completed', version: 3 },
    ];

    let journalSaveCalls = 0;

    const fetchMock = vi.fn(async (url, options = {}) => {
      const method = (options.method || 'GET').toUpperCase();
      const body = options.body ? JSON.parse(options.body) : null;

      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false, control_enabled: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_r11',
          context: { site_id: 'site_1', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [
            {
              _id: 'pat_r11',
              display_name: 'Nguyễn Minh An',
              birth: { precision: 'year', value: 1995 },
              consent_granted: true,
              version: 2,
            },
          ],
          server_time: '2026-12-03T06:00:00+00:00',
        });
      }
      if (url === '/api/family/pat_r11/history') {
        return jsonResponse({
          patient_id: 'pat_r11',
          visits,
          results: rows,
          truncated: true,
          limit_visits: 100,
          limit_results: 500,
          server_time: '2026-12-03T06:00:00+00:00',
        });
      }
      if (url === '/api/visits/asm_beta' && method === 'GET') {
        return jsonResponse({ visit: visits[1], evaluation: { ready_to_submit: true } });
      }
      if (url === '/api/results?assessment_id=asm_beta' && method === 'GET') {
        return jsonResponse({
          results: [
            {
              ...rows[5],
              is_current: true,
              assignment_current: true,
              selected_for_assessment: true,
              raw_available: false,
            },
          ],
        });
      }
      if (url === '/api/visits/asm_beta/journal' && method === 'POST') {
        journalSaveCalls += 1;
        expect(body.expected_version).toBe(3);
        expect(body.entry).toEqual({
          time_of_day: 'morning',
          activity: 'resting',
          note: 'Cảm thấy ổn định sau nghỉ ngơi',
        });
        visits[1] = {
          ...visits[1],
          version: 4,
          family_journal: { ...body.entry, updated_at: '2026-12-03T06:05:00+00:00' },
        };
        return jsonResponse({ visit: visits[1] });
      }
      if (url === '/api/devices') return jsonResponse({ devices: [], control_enabled: true });
      throw new Error(`Unexpected request: ${method} ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const qc = createAppQueryClient();

    render(
      <AppProviders queryClient={qc} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members/pat_r11/history']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // Truncated notice & 3 pages (11 items / 5 per page)
    await screen.findByText(/giới hạn tối đa 100 lượt \/ 500 kết quả/i);
    expect(screen.getByText('1–5 / 11 kết quả')).toBeInTheDocument();
    expect(screen.queryByRole('columnheader', { name: 'Chất lượng' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Trang 3' })).toBeInTheDocument();

    // Go to page 2 -> URL includes ?page=2 and shows res_0006 with observed median temp warning
    await user.click(screen.getByRole('button', { name: 'Trang 2' }));
    await waitFor(() => expect(screen.getByTestId('r11-route').textContent).toContain('page=2'));
    expect(screen.getByText('6–10 / 11 kết quả')).toBeInTheDocument();
    expect(screen.queryByText(/Trung vị 4 lần · chưa ổn định/)).not.toBeInTheDocument();

    // Open detail of row 6 (which belongs to visit asm_beta) -> calls visit + results scoped to asm_beta
    const viewButtons = screen.getAllByRole('button', { name: /Xem/i });
    await user.click(viewButtons[0]);

    const detailPanel = await screen.findByLabelText('Kết quả phiên đo đã lưu');
    expect(within(detailPanel).getByText('34.33')).toBeInTheDocument();
    expect(detailPanel.querySelector('.is-observed')).toBeNull();
    expect(within(detailPanel).queryByText('Chưa ổn định')).not.toBeInTheDocument();
    expect(within(detailPanel).queryByText('Đủ một phần chỉ số')).not.toBeInTheDocument();
    expect(within(detailPanel).queryByText(/Trung vị.*lần đọc/)).not.toBeInTheDocument();
    expect(within(detailPanel).queryByText('Mã kết quả')).not.toBeInTheDocument();
    expect(within(detailPanel).queryByText('Thuật toán & chế độ')).not.toBeInTheDocument();
    expect(within(detailPanel).queryByText('—')).not.toBeInTheDocument();
    expect(screen.getByTestId('r11-route').textContent).toBe('/members/pat_r11/history/res_0006?page=2');

    // Save post-measurement journal on asm_beta -> preserves result metrics (34.33 still there)
    await user.selectOptions(screen.getByLabelText(/Thời điểm trong ngày/), 'morning');
    await user.selectOptions(screen.getByLabelText(/Hoàn cảnh đo/), 'resting');
    await user.type(screen.getByLabelText(/Cảm nhận và ghi chú sau đo/), 'Cảm thấy ổn định sau nghỉ ngơi');
    await user.click(screen.getByRole('button', { name: 'Lưu nhật ký sau đo' }));
    await waitFor(() => expect(journalSaveCalls).toBe(1));
    expect(within(detailPanel).getByText('34.33')).toBeInTheDocument();

    // Apply UTC+7 date filter excluding 2026-12-01 -> res_0006 is outside range, so detail is NOT kept!
    await user.type(screen.getByLabelText(/Từ ngày \(UTC\+7\)/), '2026-12-03');
    await waitFor(() => expect(screen.queryByLabelText('Kết quả phiên đo đã lưu')).not.toBeInTheDocument());
    expect(screen.getByText(/nằm ngoài khoảng ngày đang lọc/i)).toBeInTheDocument();
  });

  it('blocks saving JournalForm while active_request_id exists', () => {
    render(
      <JournalForm
        visit={{ _id: 'asm_busy', version: 2, active_request_id: 'req_running' }}
        hasActiveRequest
        api={{ tracking: { saveVisitJournal: vi.fn() } }}
      />,
    );
    expect(screen.getByText(/Đang có yêu cầu đo hoạt động trên thiết bị/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Lưu nhật ký sau đo' })).toBeDisabled();
  });
});
