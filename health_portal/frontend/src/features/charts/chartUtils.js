import { deduplicateHistoryResults, formatVnDateTime } from '../results/resultsUtils.js';

export const SVG_SIGNAL_DIMS = {
  width: 680,
  height: 215,
  padLeft: 55,
  padRight: 25,
  padTop: 25,
  padBottom: 45,
};

export const SVG_TREND_DIMS = {
  width: 660,
  height: 230,
  padLeft: 60,
  padRight: 40,
  padTop: 35,
  padBottom: 50,
};

export const TREND_METRIC_TABS = [
  { key: 'bpm', label: 'Nhịp mạch', unit: 'bpm', digits: 1, color: '#3979d9' },
  { key: 'spo2', label: 'SpO₂', unit: '%', digits: 1, color: '#6d28d9' },
  { key: 'surface_temperature', label: 'Nhiệt bề mặt', unit: '°C', digits: 2, color: '#d88b25' },
];

export const WAVEFORM_ERROR_LABELS = {
  raw_unavailable: 'Dữ liệu raw gốc đã hết hạn hoặc không còn đủ; chỉ số đã lưu vẫn được giữ nguyên.',
  raw_changed: 'Dữ liệu thô không khớp chữ ký kiểm tra toàn vẹn; không hiển thị đồ thị raw.',
  raw_incomplete: 'Số mẫu raw thu được chưa đủ để dựng đồ thị phiên đo.',
  result_assignment_changed: 'Kết quả này không còn gắn với lượt đo hiện hành.',
};

/**
 * Builds SVG polyline paths from `[t, v]` tuples, breaking the path cleanly
 * whenever a sample or metric point is null / non-finite (no interpolation across gaps).
 */
export function buildSegmentedPath(series, dims = SVG_SIGNAL_DIMS) {
  const valid = [];
  for (let i = 0; i < series.length; i += 1) {
    const pt = series[i];
    if (pt && Number.isFinite(pt[0]) && Number.isFinite(pt[1])) {
      valid.push(pt);
    }
  }
  if (valid.length === 0) {
    return {
      path: '',
      validPoints: [],
      yTicks: [],
      xTicks: [],
      yMin: 0,
      yMax: 1,
      xMin: 0,
      xMax: 1,
    };
  }

  let lo = Infinity;
  let hi = -Infinity;
  let start = Infinity;
  let end = -Infinity;
  for (let i = 0; i < valid.length; i += 1) {
    const [t, v] = valid[i];
    if (v < lo) lo = v;
    if (v > hi) hi = v;
    if (t < start) start = t;
    if (t > end) end = t;
  }

  const pad = (hi - lo) * 0.08 || 0.5;
  const yMin = lo - pad;
  const yMax = hi + pad;
  const xMin = start;
  const xMax = Math.max(end, start + 0.01);

  const plotW = dims.width - dims.padLeft - dims.padRight;
  const plotH = dims.height - dims.padTop - dims.padBottom;
  const yBase = dims.height - dims.padBottom;

  const mapX = (t) => dims.padLeft + ((t - xMin) / (xMax - xMin)) * plotW;
  const mapY = (v) => yBase - ((v - yMin) / (yMax - yMin)) * plotH;

  let path = '';
  let connected = false;
  for (let i = 0; i < series.length; i += 1) {
    const pt = series[i];
    if (!pt || !Number.isFinite(pt[0]) || !Number.isFinite(pt[1])) {
      connected = false;
      continue;
    }
    const xCoord = mapX(pt[0]).toFixed(2);
    const yCoord = mapY(pt[1]).toFixed(2);
    path += `${connected ? 'L' : 'M'}${xCoord},${yCoord}`;
    connected = true;
  }

  const yTicks = [0, 1, 2, 3, 4].map((idx) => ({
    y: dims.padTop + (idx * plotH) / 4,
    value: yMax - (idx * (yMax - yMin)) / 4,
  }));

  const xTicks = [0, 1, 2, 3, 4, 5].map((idx) => ({
    x: dims.padLeft + (idx * plotW) / 5,
    value: xMin + ((xMax - xMin) * idx) / 5,
  }));

  return {
    path,
    validPoints: valid.map(([t, v]) => ({ t, v, x: mapX(t), y: mapY(v) })),
    yTicks,
    xTicks,
    yMin,
    yMax,
    xMin,
    xMax,
  };
}

export function computeSignalSeries(waveform, result, { plotMode = 'filtered', plotFull = false } = {}) {
  if (!waveform) {
    return {
      isFiltered: false,
      fromSeconds: 0,
      untilSeconds: 0,
      irSeries: [],
      redSeries: [],
      objectTempSeries: [],
      ambientTempSeries: [],
      totalDurationSeconds: 0,
    };
  }

  const rate = Number(waveform.sample_rate_hz) || 100;
  const count = Number(waveform.count) || waveform.ir?.length || 0;
  const totalDurationSeconds = count / rate;
  const canUseFiltered = plotMode !== 'raw' && Array.isArray(waveform.filtered) && waveform.filtered.length > 0;
  const selected = result?.quality?.selected_window;

  const fromSeconds =
    canUseFiltered && !plotFull ? Number(selected?.start_seconds ?? 0.75) : 0;
  const untilSeconds =
    canUseFiltered && !plotFull
      ? Number(selected?.end_seconds ?? Math.max(0.75, totalDurationSeconds - 0.75))
      : totalDurationSeconds;

  let irSeries;
  let redSeries;

  if (canUseFiltered) {
    irSeries = [];
    redSeries = [];
    for (let i = 0; i < waveform.filtered.length; i += 1) {
      const pt = waveform.filtered[i];
      if (!pt || pt.t < fromSeconds || pt.t > untilSeconds) continue;
      irSeries.push([pt.t, pt.ir_ac]);
      redSeries.push([pt.t, pt.red_ac]);
    }
  } else {
    const irArr = waveform.ir || [];
    const redArr = waveform.red || [];
    irSeries = new Array(irArr.length);
    redSeries = new Array(redArr.length);
    for (let i = 0; i < irArr.length; i += 1) {
      const t = i / rate;
      irSeries[i] = [t, irArr[i]];
      redSeries[i] = [t, redArr[i]];
    }
  }

  const temps = waveform.temperatures || [];
  const objectTempSeries = temps.map((p) => [p?.t, p?.object_temp]);
  const ambientTempSeries = temps.map((p) => [p?.t, p?.ambient_temp]);

  return {
    isFiltered: canUseFiltered,
    fromSeconds,
    untilSeconds,
    irSeries,
    redSeries,
    objectTempSeries,
    ambientTempSeries,
    totalDurationSeconds,
  };
}

export function formatSampleReadout(waveform, index) {
  if (!waveform || !Array.isArray(waveform.ir) || waveform.ir.length === 0) return 'Chưa có mẫu';
  const rate = Number(waveform.sample_rate_hz) || 100;
  const safeIdx = Math.max(0, Math.min(waveform.ir.length - 1, Number(index) || 0));
  const sec = (safeIdx / rate).toFixed(2);
  const irVal = waveform.ir[safeIdx] ?? '—';
  const redVal = waveform.red?.[safeIdx] ?? '—';
  return `${sec} s · IR ${irVal} · RED ${redVal}`;
}

/**
 * Builds daily single-member trend points in ascending UTC+7 chronological order.
 * Strictly connects ONLY points with `technical_valid === true`. Unstable medians or
 * failed/partial metrics yield `v: null` so the line breaks cleanly at missing intervals.
 */
export function buildTrendSeries(results = [], key = 'bpm') {
  const deduped = deduplicateHistoryResults(results)
    .slice()
    .sort((a, b) => new Date(a.computed_at || 0).getTime() - new Date(b.computed_at || 0).getTime());

  const spec = TREND_METRIC_TABS.find((t) => t.key === key) || TREND_METRIC_TABS[0];

  const points = deduped.map((row) => {
    const t = new Date(row.computed_at || 0).getTime();
    const metric = row?.metrics?.[spec.key];
    const isValid =
      metric?.technical_valid === true &&
      metric.value !== null &&
      metric.value !== undefined &&
      Number.isFinite(Number(metric.value));
    const { date, time } = formatVnDateTime(row.computed_at);
    return {
      result: row,
      resultId: row._id,
      t,
      v: isValid ? Number(metric.value) : null,
      dateLabel: date,
      timeLabel: time,
      fullLabel: `${date} ${time}`,
    };
  });

  const validPoints = points.filter((p) => p.v !== null && Number.isFinite(p.t));
  let path = '';
  let mappedValid = [];

  if (validPoints.length > 0 && points.length > 0) {
    let lo = Infinity;
    let hi = -Infinity;
    for (let i = 0; i < validPoints.length; i += 1) {
      if (validPoints[i].v < lo) lo = validPoints[i].v;
      if (validPoints[i].v > hi) hi = validPoints[i].v;
    }
    const pad = (hi - lo) * 0.15 || 1;
    const yMin = lo - pad;
    const yMax = hi + pad;

    const finiteTimes = points.filter((p) => Number.isFinite(p.t)).map((p) => p.t);
    const firstT = Math.min(...finiteTimes);
    const lastT = Math.max(...finiteTimes);

    const plotW = SVG_TREND_DIMS.width - SVG_TREND_DIMS.padLeft - SVG_TREND_DIMS.padRight;
    const plotH = SVG_TREND_DIMS.height - SVG_TREND_DIMS.padTop - SVG_TREND_DIMS.padBottom;
    const yBase = SVG_TREND_DIMS.height - SVG_TREND_DIMS.padBottom;

    const mapX = (t) =>
      lastT === firstT
        ? SVG_TREND_DIMS.padLeft + plotW / 2
        : SVG_TREND_DIMS.padLeft + ((t - firstT) / (lastT - firstT)) * plotW;
    const mapY = (v) => yBase - ((v - yMin) / (yMax - yMin)) * plotH;

    let connected = false;
    for (let i = 0; i < points.length; i += 1) {
      const p = points[i];
      if (p.v === null || !Number.isFinite(p.t)) {
        connected = false;
        continue;
      }
      const x = mapX(p.t);
      const y = mapY(p.v);
      path += `${connected ? 'L' : 'M'}${x.toFixed(2)},${y.toFixed(2)}`;
      connected = true;
      mappedValid.push({ ...p, x, y });
    }

    const yTicks = [0, 1, 2, 3, 4].map((idx) => ({
      y: SVG_TREND_DIMS.padTop + (idx * plotH) / 4,
      value: yMax - (idx * (yMax - yMin)) / 4,
    }));

    return {
      spec,
      points,
      validPoints: mappedValid,
      path,
      yTicks,
      totalCount: points.length,
      validCount: mappedValid.length,
      skippedCount: points.length - mappedValid.length,
    };
  }

  return {
    spec,
    points,
    validPoints: [],
    path: '',
    yTicks: [],
    totalCount: points.length,
    validCount: 0,
    skippedCount: points.length,
  };
}
