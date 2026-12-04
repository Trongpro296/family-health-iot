import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { WAVEFORM_CACHE_OPTIONS, queryKeys } from '../../app/queryClient.js';
import { Button, ErrorBanner, Skeleton } from '../../components/ui/index.js';
import { useOptionalSession } from '../../hooks/useSession.js';
import SignalChart from './SignalChart.jsx';
import TemperatureChart from './TemperatureChart.jsx';
import {
  WAVEFORM_ERROR_LABELS,
  computeSignalSeries,
  formatSampleReadout,
} from './chartUtils.js';

export default function WaveformPanel({
  result,
  memberId = '',
  api,
  enabled = false,
  sessionGeneration: propGeneration,
  siteId: propSiteId,
}) {
  const sessionCtx = useOptionalSession();
  const sessionGeneration = propGeneration ?? sessionCtx?.sessionGeneration ?? 1;
  const siteId = propSiteId ?? sessionCtx?.siteId ?? 'no-site';

  const [plotMode, setPlotMode] = useState('filtered');
  const [plotFull, setPlotFull] = useState(false);
  const [cursorState, setCursorState] = useState({ resultId: '', index: 0 });

  const resultId = result?._id || '';
  const rawAvailable = result?.raw_available === true;
  const cursorIndex = cursorState.resultId === resultId ? cursorState.index : 0;

  // Lazy-fetch waveform ONLY when the panel is explicitly expanded AND raw_available is verified true.
  // React Query cancels in-flight AbortSignal when switching results/members/closing or logging out.
  const waveformQuery = useQuery({
    queryKey: queryKeys.resultWaveform(sessionGeneration, siteId, memberId || 'none', resultId),
    queryFn: ({ signal }) => api.results.getWaveform(resultId, { signal }),
    enabled: Boolean(enabled && api && resultId && rawAvailable),
    ...WAVEFORM_CACHE_OPTIONS,
  });

  const computed = useMemo(
    () => waveformQuery.data?.waveform ? computeSignalSeries(waveformQuery.data.waveform, result, { plotMode, plotFull }) : null,
    [waveformQuery.data, result, plotMode, plotFull],
  );

  if (!enabled) {
    return null;
  }

  if (!rawAvailable) {
    return (
      <div className="in-notice" role="status">
        <span>
          {WAVEFORM_ERROR_LABELS.raw_unavailable}
        </span>
      </div>
    );
  }

  if (waveformQuery.isLoading) {
    return <Skeleton rows={4} label="Đang tải dữ liệu đồ thị đúng phiên đo…" />;
  }

  if (waveformQuery.error) {
    const code = waveformQuery.error?.code;
    const friendly =
      WAVEFORM_ERROR_LABELS[code] ||
      waveformQuery.error?.message ||
      'Chưa tải được dữ liệu waveform của phiên đo này.';
    return (
      <div className="in-focus-stack">
        <ErrorBanner
          title="Không thể dựng biểu đồ phiên đo"
          message={friendly}
          onRetry={() => void waveformQuery.refetch()}
        />
        <p className="fine-print">Các chỉ số đã lưu phía trên vẫn được giữ nguyên.</p>
      </div>
    );
  }

  const waveform = waveformQuery.data?.waveform;
  if (!waveform || (waveform.result_id && waveform.result_id !== resultId)) {
    return <Skeleton rows={3} label="Đang đồng bộ dữ liệu phiên đo…" />;
  }

  const hasFilteredCurve = Array.isArray(waveform.filtered) && waveform.filtered.length > 0;
  const maxSampleIndex = Math.max(0, (waveform.ir?.length || waveform.count || 1) - 1);

  return (
    <div className="in-waveform-panel" aria-label="Biểu đồ tín hiệu và nhiệt độ phiên đo">
      <div className="in-waveform-head">
        <p className="fine-print">
          {waveform.count} mẫu ·{' '}
          {waveform.sample_rate_hz} Hz
        </p>

        <div className="in-waveform-toolbar">
          <div className="in-segmented" role="group" aria-label="Chế độ tín hiệu">
            <button
              type="button"
              className={computed.isFiltered ? 'is-active' : undefined}
              aria-pressed={computed.isFiltered}
              onClick={() => setPlotMode('filtered')}
              disabled={!hasFilteredCurve}
            >
              Đã lọc · xem nhịp
            </button>
            <button
              type="button"
              className={!computed.isFiltered ? 'is-active' : undefined}
              aria-pressed={!computed.isFiltered}
              onClick={() => setPlotMode('raw')}
            >
              Tín hiệu gốc
            </button>
          </div>

          {computed.isFiltered && (
            <Button variant="text" onClick={() => setPlotFull((prev) => !prev)}>
              {plotFull ? 'Xem đoạn đánh giá' : 'Xem toàn phiên'}
            </Button>
          )}
        </div>
      </div>

      <p className="fine-print">
        {computed.isFiltered
          ? `${waveform.filter_label || 'Đã lọc khử trôi'} · ${computed.fromSeconds.toFixed(2)}–${computed.untilSeconds.toFixed(2)} giây.`
          : 'Tín hiệu gốc có mức nền DC lớn; dao động nhịp nhỏ có thể bị nén trên thang toàn phiên.'}
      </p>

      <div className="in-waveform-grid">
        <SignalChart
          title="Tín hiệu IR"
          series={computed.irSeries}
          color="#3979d9"
          unit={computed.isFiltered ? 'AC (ADC)' : 'ADC'}
          digits={0}
        />
        <SignalChart
          title="Tín hiệu RED"
          series={computed.redSeries}
          color="#d95475"
          unit={computed.isFiltered ? 'AC (ADC)' : 'ADC'}
          digits={0}
        />
        <TemperatureChart
          title="Nhiệt độ bề mặt"
          series={computed.objectTempSeries}
          color="#d88b25"
        />
        <TemperatureChart
          title="Nhiệt độ cảm biến / môi trường"
          series={computed.ambientTempSeries}
          color="#6d63c9"
        />
      </div>

      <div className="in-sample-inspector">
        <label htmlFor={`waveform-cursor-${resultId}`}>
          <span>Xem giá trị gốc theo mẫu</span>
          <input
            id={`waveform-cursor-${resultId}`}
            type="range"
            min={0}
            max={maxSampleIndex}
            step={1}
            value={Math.min(cursorIndex, maxSampleIndex)}
            aria-valuetext={formatSampleReadout(waveform, cursorIndex)}
            onChange={(e) =>
              setCursorState({ resultId, index: Number(e.target.value) })
            }
          />
        </label>
        <output htmlFor={`waveform-cursor-${resultId}`}>
          {formatSampleReadout(waveform, cursorIndex)}
        </output>
      </div>

    </div>
  );
}
