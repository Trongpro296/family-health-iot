import { performance } from 'node:perf_hooks';
import { writeFileSync } from 'node:fs';
import { buildTrendSeries, computeSignalSeries, buildSegmentedPath } from '../src/features/charts/chartUtils.js';

const results = Array.from({ length: 500 }, (_, i) => ({ _id: `res_${i}`, request_id: `req_${i}`, computed_at: new Date(Date.UTC(2026, 11, 1) + i * 60000).toISOString(), metrics: { bpm: { value: 70 + i % 20, technical_valid: i % 10 !== 0 } } }));
const waveform = { count: 1500, sample_rate_hz: 100, ir: Array.from({ length: 1500 }, (_, i) => 80000 + 900 * Math.sin(i)), red: Array.from({ length: 1500 }, (_, i) => 70000 + 600 * Math.sin(i)), temperatures: [] };
const samples = Array.from({ length: 3 }, () => {
  let start = performance.now();
  const trend = buildTrendSeries(results, 'bpm');
  const trendMs = performance.now() - start;
  start = performance.now();
  const series = computeSignalSeries(waveform, {}, { plotMode: 'raw', plotFull: true });
  buildSegmentedPath(series.irSeries);
  buildSegmentedPath(series.redSeries);
  return { trend500Ms: trendMs, signal1500Ms: performance.now() - start, validPoints: trend.validCount };
});
writeFileSync(process.argv[2], JSON.stringify({ kind: 'pure_js_cpu_not_dom_render', samples }, null, 2));
console.log(samples);
