import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClientProvider } from '@tanstack/react-query';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  TrendChart,
  WaveformPanel,
  buildSegmentedPath,
  buildTrendSeries,
  computeSignalSeries,
  formatSampleReadout,
} from '../src/features/charts/index.js';
import { ResultDetail } from '../src/features/results/index.js';

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

function makeSyntheticWaveform(resultId = 'res_w1', count = 1500) {
  const ir = new Array(count);
  const red = new Array(count);
  const filtered = new Array(count);
  for (let i = 0; i < count; i += 1) {
    const t = i / 100;
    const wave = Math.sin(2 * Math.PI * 1.3 * t);
    ir[i] = Math.round(80000 + 1200 * wave);
    red[i] = Math.round(70000 + 800 * wave);
    filtered[i] = { t, ir_ac: 1200 * wave, red_ac: 800 * wave };
  }
  const temperatures = [
    { t: 0.5, object_temp: 34.81, ambient_temp: 26.4 },
    { t: 5.0, object_temp: 34.83, ambient_temp: 26.42 },
    { t: 10.0, object_temp: 34.82, ambient_temp: 26.41 },
  ];
  return {
    result_id: resultId,
    session_id: `demo-esp32-${resultId}`,
    sample_rate_hz: 100,
    count,
    ir,
    red,
    filtered,
    filter_label: 'Bandpass 0.5–3.5 Hz · khử xu hướng DC',
    temperatures,
  };
}

const BASE_RESULT = {
  _id: 'res_w1',
  assessment_id: 'asm_w1',
  patient_id: 'pat_c1',
  request_id: 'req_w1',
  session_id: 'demo-esp32-res_w1',
  computed_at: '2026-12-03T05:00:00+00:00',
  outcome: 'usable',
  revision: 1,
  algorithm_version: 'algo-v2.1',
  raw_available: true,
  metrics: {
    bpm: { value: 78.0, technical_valid: true, unit: 'bpm' },
    spo2: { value: 98.2, technical_valid: true, unit: '%' },
    surface_temperature: { value: 34.82, technical_valid: true, unit: 'degC' },
  },
  quality: {
    selected_window: { start_seconds: 1.5, end_seconds: 12.5 },
    temperature: { object: { value: 34.82, count: 10, stable: true } },
  },
};

describe('R12 chartUtils segmentation, trend validation & 1500/500 benchmark', () => {
  it('breaks polyline cleanly across null gaps without interpolation and builds 4-channel series', () => {
    const seg = buildSegmentedPath([
      [0, 10],
      [1, 20],
      [2, null],
      [3, 15],
      [4, 25],
    ]);
    // Expect two M commands (line broken at index 2 gap)
    expect((seg.path.match(/M/g) || []).length).toBe(2);
    expect(seg.validPoints).toHaveLength(4);

    const wf = makeSyntheticWaveform('res_w1', 1500);
    const filteredView = computeSignalSeries(wf, BASE_RESULT, { plotMode: 'filtered', plotFull: false });
    expect(filteredView.isFiltered).toBe(true);
    expect(filteredView.fromSeconds).toBe(1.5);
    expect(filteredView.untilSeconds).toBe(12.5);
    expect(filteredView.irSeries.length).toBeLessThan(1500);

    const rawView = computeSignalSeries(wf, BASE_RESULT, { plotMode: 'raw', plotFull: true });
    expect(rawView.isFiltered).toBe(false);
    expect(rawView.irSeries).toHaveLength(1500);
    expect(rawView.redSeries).toHaveLength(1500);
    expect(formatSampleReadout(wf, 50)).toContain('0.50 s · IR ');
  });

  it('connects only technical_valid trend points, breaks on unstable temp medians, and dedupes revisions', () => {
    const results = [
      {
        _id: 'r1',
        request_id: 'req_1',
        revision: 1,
        computed_at: '2026-12-01T08:00:00+07:00',
        metrics: {
          bpm: { value: 74, technical_valid: true },
          surface_temperature: { value: 34.9, technical_valid: true },
        },
      },
      {
        // Unstable median temp -> technical_valid: false -> MUST break temperature line!
        _id: 'r2',
        request_id: 'req_2',
        revision: 1,
        computed_at: '2026-12-02T08:00:00+07:00',
        metrics: {
          bpm: { value: 80, technical_valid: true },
          surface_temperature: { value: 34.1, technical_valid: false },
        },
        quality: { temperature: { object: { value: 34.1, count: 4, stable: false } } },
      },
      {
        // Older revision for req_3 -> superseded by revision 2
        _id: 'r3_old',
        request_id: 'req_3',
        revision: 1,
        computed_at: '2026-12-03T08:00:00+07:00',
        metrics: {
          bpm: { value: 99, technical_valid: true },
          surface_temperature: { value: 35.4, technical_valid: true },
        },
      },
      {
        _id: 'r3_new',
        request_id: 'req_3',
        revision: 2,
        computed_at: '2026-12-03T08:00:05+07:00',
        metrics: {
          bpm: { value: 76, technical_valid: true },
          surface_temperature: { value: 35.1, technical_valid: true },
        },
      },
    ];

    const tempTrend = buildTrendSeries(results, 'surface_temperature');
    expect(tempTrend.totalCount).toBe(3); // deduped req_3
    expect(tempTrend.validCount).toBe(2);
    expect(tempTrend.skippedCount).toBe(1);
    expect((tempTrend.path.match(/M/g) || []).length).toBe(2); // line broken at r2 unstable median!
    expect(tempTrend.validPoints.map((p) => p.resultId)).toEqual(['r1', 'r3_new']);
  });

  it('benchmarks 1500 samples/channel and 500 history results well within interactive UI budgets', () => {
    const wf = makeSyntheticWaveform('res_bench', 1500);
    const t0 = performance.now();
    const raw = computeSignalSeries(wf, BASE_RESULT, { plotMode: 'raw', plotFull: true });
    const irSeg = buildSegmentedPath(raw.irSeries);
    const redSeg = buildSegmentedPath(raw.redSeries);
    const waveformMs = performance.now() - t0;

    expect(irSeg.validPoints).toHaveLength(1500);
    expect(redSeg.validPoints).toHaveLength(1500);
    expect(waveformMs).toBeLessThan(200);

    const rows500 = Array.from({ length: 500 }, (_, i) => ({
      _id: `r_${i}`,
      request_id: `rq_${i}`,
      revision: 1,
      computed_at: new Date(Date.UTC(2026, 0, 1) + i * 3600_000).toISOString(),
      metrics: {
        bpm: { value: 70 + (i % 15), technical_valid: i % 10 !== 0 },
        spo2: { value: 98, technical_valid: true },
        surface_temperature: { value: 34.8, technical_valid: true },
      },
    }));
    const t1 = performance.now();
    const trend500 = buildTrendSeries(rows500, 'bpm');
    const trendMs = performance.now() - t1;

    expect(trend500.totalCount).toBe(500);
    expect(trend500.validCount).toBe(450);
    expect(trendMs).toBeLessThan(150);
  });
});

describe('R12 lazy WaveformPanel, abort on result switch, raw errors & TrendChart UI', () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('keeps WaveformPanel collapsed without fetching until opened, switches filtered/ADC/sample, and cancels stale response on result switch', async () => {
    const user = userEvent.setup();
    let resolveA;
    let signalA;

    const wfA = makeSyntheticWaveform('res_w1', 1500);
    const wfB = makeSyntheticWaveform('res_w2', 1500);

    const fetchMock = vi.fn((url, options = {}) => {
      if (url === '/api/results/res_w1/waveform') {
        signalA = options.signal;
        return new Promise((resolve, reject) => {
          resolveA = () => resolve(jsonResponse({ waveform: wfA }));
          options.signal?.addEventListener('abort', () => {
            reject(new DOMException('Aborted', 'AbortError'));
          });
        });
      }
      if (url === '/api/results/res_w2/waveform') {
        return Promise.resolve(jsonResponse({ waveform: wfB }));
      }
      return Promise.reject(new Error(`Unexpected URL: ${url}`));
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const qc = createAppQueryClient();
    const api = {
      results: {
        getWaveform: (id, opts) => client.request(`/api/results/${id}/waveform`, { method: 'GET', ...opts }),
      },
    };

    const { rerender } = render(
      <QueryClientProvider client={qc}>
        <ResultDetail
          member={{ id: 'pat_c1', name: 'Nguyễn Minh An', shortId: 'HS-0000-00C1' }}
          visit={{ _id: 'asm_w1', reason: 'Đo định kỳ', version: 2 }}
          result={BASE_RESULT}
          api={api}
          sessionGeneration={1}
          siteId="site_1"
        />
      </QueryClientProvider>,
    );

    // Collapsed by default -> ZERO waveform requests!
    expect(fetchMock).not.toHaveBeenCalled();

    // Expand waveform details -> fetches res_w1
    await user.click(screen.getByText(/Biểu đồ tín hiệu và nhiệt độ/));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));
    expect(signalA).toBeDefined();

    // Switch to result B while A is still pending -> aborts A and fetches B
    const resultB = { ...BASE_RESULT, _id: 'res_w2', session_id: 'demo-esp32-res_w2' };
    rerender(
      <QueryClientProvider client={qc}>
        <ResultDetail
          member={{ id: 'pat_c1', name: 'Nguyễn Minh An', shortId: 'HS-0000-00C1' }}
          visit={{ _id: 'asm_w1', reason: 'Đo định kỳ', version: 2 }}
          result={resultB}
          api={api}
          sessionGeneration={1}
          siteId="site_1"
        />
      </QueryClientProvider>,
    );

    // Re-open B (state resets closed when switching result ID)
    await user.click(screen.getByText(/Biểu đồ tín hiệu và nhiệt độ/));
    await screen.findByText('Tín hiệu IR');
    expect(signalA.aborted).toBe(true);
    expect(screen.getByRole('heading', { name: 'Tín hiệu RED' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Nhiệt độ bề mặt' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Nhiệt độ cảm biến / môi trường' })).toBeInTheDocument();

    // Even if stale resolveA is called manually later, UI strictly holds B
    resolveA?.();
    expect(screen.queryByText(/demo-esp32-res_w2/)).not.toBeInTheDocument();
    expect(screen.queryByText(/demo-esp32-res_w1/)).not.toBeInTheDocument();

    // Toggle full session & ADC mode + inspect sample slider
    await user.click(screen.getByRole('button', { name: 'Xem toàn phiên' }));
    expect(screen.getByRole('button', { name: 'Xem đoạn đánh giá' })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Tín hiệu gốc' }));
    expect(screen.getByText(/Tín hiệu gốc có mức nền DC lớn/)).toBeInTheDocument();

    const slider = screen.getByRole('slider');
    fireEvent.change(slider, { target: { value: '100' } });
    expect(screen.getByText(/1\.00 s · IR/)).toBeInTheDocument();
  });

  it('shows friendly message & retry without hiding saved metrics when raw is unavailable or checksum mismatches', async () => {
    const qc = createAppQueryClient();
    const { rerender } = render(
      <QueryClientProvider client={qc}>
        <WaveformPanel
          result={{ ...BASE_RESULT, raw_available: false }}
          memberId="pat_c1"
          api={{ results: { getWaveform: vi.fn() } }}
          enabled
        />
      </QueryClientProvider>,
    );
    expect(screen.getByText(/Raw gốc đã hết hạn hoặc không còn đủ/i)).toBeInTheDocument();

    const checksumErr = Object.assign(new Error('Checksum error'), { code: 'raw_changed' });
    const getWaveform = vi.fn(async () => {
      throw checksumErr;
    });
    rerender(
      <QueryClientProvider client={qc}>
        <WaveformPanel
          result={{ ...BASE_RESULT, raw_available: true }}
          memberId="pat_c1"
          api={{ results: { getWaveform } }}
          enabled
        />
      </QueryClientProvider>,
    );
    expect(await screen.findByText(/không khớp chữ ký kiểm tra toàn vẹn/i)).toBeInTheDocument();
    expect(screen.getByText(/Các chỉ số đã lưu phía trên vẫn được giữ nguyên/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Thử tải lại' })).toBeInTheDocument();
  });

  it('switches TrendChart tabs cleanly per metric and breaks lines on unstable temps', async () => {
    const user = userEvent.setup();
    render(
      <TrendChart
        memberName="Nguyễn Minh An"
        results={[
          {
            _id: 'tr_1',
            request_id: 'rq_1',
            computed_at: '2026-12-01T08:00:00+07:00',
            metrics: {
              bpm: { value: 74.0, technical_valid: true },
              spo2: { value: 98.0, technical_valid: true },
              surface_temperature: { value: 34.9, technical_valid: true },
            },
          },
          {
            _id: 'tr_2',
            request_id: 'rq_2',
            computed_at: '2026-12-02T08:00:00+07:00',
            metrics: {
              bpm: { value: 78.0, technical_valid: true },
              spo2: { value: null, technical_valid: false },
              surface_temperature: { value: 34.1, technical_valid: false },
            },
          },
        ]}
      />,
    );

    expect(document.querySelectorAll('.in-chart-point')).toHaveLength(2);
    expect(screen.queryByText(/điểm đạt chuẩn kỹ thuật/)).not.toBeInTheDocument();
    await user.click(screen.getByRole('tab', { name: /SpO₂/ }));
    expect(document.querySelectorAll('.in-chart-point')).toHaveLength(1);
    await user.click(screen.getByRole('tab', { name: /Nhiệt bề mặt/ }));
    expect(document.querySelectorAll('.in-chart-point')).toHaveLength(1);
  });
});
