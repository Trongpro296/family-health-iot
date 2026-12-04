import { useId, useMemo, useState } from 'react';
import {
  SVG_TREND_DIMS,
  TREND_METRIC_TABS,
  buildTrendSeries,
} from './chartUtils.js';

export default function TrendChart({
  results = [],
  memberName = '',
}) {
  const chartId = useId();
  const [activeTab, setActiveTab] = useState('bpm');
  const [selectedResultId, setSelectedResultId] = useState('');

  const trend = useMemo(() => buildTrendSeries(results, activeTab), [results, activeTab]);
  const selectedPoint =
    trend.validPoints.find((p) => p.resultId === selectedResultId) ||
    trend.validPoints[trend.validPoints.length - 1] ||
    null;

  return (
    <section className="in-panel in-trend-wrap" aria-label="Xu hướng chỉ số theo ngày">
      <div className="panel-head">
        <div>
          <h2>Thay đổi qua các lần đo{memberName ? ` · ${memberName}` : ''}</h2>
          <p>
            {trend.totalCount} phiên trong khoảng đã chọn
          </p>
        </div>

        <div className="in-segmented" role="tablist" aria-label="Chọn chỉ số xu hướng">
          {TREND_METRIC_TABS.map((tab) => (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={activeTab === tab.key}
              id={`${chartId}-${tab.key}`}
              aria-controls={`${chartId}-panel`}
              tabIndex={activeTab === tab.key ? 0 : -1}
              onKeyDown={(event) => {
                if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) return;
                event.preventDefault();
                const index = TREND_METRIC_TABS.findIndex((item) => item.key === tab.key);
                const next = event.key === 'Home' ? 0 : event.key === 'End' ? TREND_METRIC_TABS.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + TREND_METRIC_TABS.length) % TREND_METRIC_TABS.length;
                setActiveTab(TREND_METRIC_TABS[next].key);
                event.currentTarget.parentElement.children[next].focus();
              }}
              className={activeTab === tab.key ? 'is-active' : undefined}
              onClick={() => setActiveTab(tab.key)}
            >
              {tab.label} ({tab.unit})
            </button>
          ))}
        </div>
      </div>

      <div className="in-showcase-pad" role="tabpanel" id={`${chartId}-panel`} aria-labelledby={`${chartId}-${activeTab}`}>
        {trend.validCount === 0 ? (
          <p className="fine-print">
            Chưa đủ dữ liệu cho chỉ số{' '}
            <strong>{trend.spec.label}</strong> trong khoảng ngày đang lọc.
          </p>
        ) : (
          <>
            <div className="in-chart-scroll" tabIndex={0} role="region" aria-label="Biểu đồ xu hướng, cuộn ngang để xem đầy đủ">
            <svg
              className="in-trend-svg"
              viewBox={`0 0 ${SVG_TREND_DIMS.width} ${SVG_TREND_DIMS.height}`}
              role="img"
              aria-label={`Xu hướng ${trend.spec.label} theo thời gian (UTC+7)`}
            >
              <title>{`${trend.spec.label} (${trend.spec.unit})`}</title>
              {trend.yTicks.map((tick, idx) => (
                <g key={idx}>
                  <line
                    className="in-chart-grid"
                    x1={SVG_TREND_DIMS.padLeft}
                    x2={SVG_TREND_DIMS.width - SVG_TREND_DIMS.padRight}
                    y1={tick.y}
                    y2={tick.y}
                  />
                  <text x={SVG_TREND_DIMS.padLeft - 8} y={tick.y + 4} textAnchor="end">
                    {tick.value.toFixed(trend.spec.digits)}
                  </text>
                </g>
              ))}

              <path d={trend.path} fill="none" stroke={trend.spec.color} strokeWidth="2.2" />

              {trend.validPoints.map((pt) => (
                <circle
                  key={pt.resultId}
                  cx={pt.x}
                  cy={pt.y}
                  r={selectedPoint?.resultId === pt.resultId ? 6 : 4}
                  fill={selectedPoint?.resultId === pt.resultId ? '#111827' : trend.spec.color}
                  stroke="#fff"
                  strokeWidth="1.5"
                  className="in-chart-point"
                  onClick={() => setSelectedResultId(pt.resultId)}
                >
                  <title>{`${pt.fullLabel}: ${pt.v.toFixed(trend.spec.digits)} ${trend.spec.unit}`}</title>
                </circle>
              ))}

              <text x={SVG_TREND_DIMS.padLeft} y={SVG_TREND_DIMS.height - 20}>
                {trend.validPoints[0].fullLabel}
              </text>
              <text
                x={SVG_TREND_DIMS.width - SVG_TREND_DIMS.padRight}
                y={SVG_TREND_DIMS.height - 8}
                textAnchor="end"
              >
                {trend.validPoints[trend.validPoints.length - 1].fullLabel}
              </text>
              <text x={SVG_TREND_DIMS.width / 2} y={18} textAnchor="middle">
                {`${trend.spec.label} (${trend.spec.unit})`}
              </text>
            </svg>
            </div>
            <label className="in-point-selector">
              Chọn lần đo để đọc giá trị
              <select value={selectedPoint?.resultId || ''} onChange={(event) => setSelectedResultId(event.target.value)}>
                {trend.validPoints.map((point) => <option key={point.resultId} value={point.resultId}>{point.fullLabel} · {point.v.toFixed(trend.spec.digits)} {trend.spec.unit}</option>)}
              </select>
            </label>

            {selectedPoint && (
              <p className="fine-print" aria-live="polite" aria-atomic="true">
                Điểm đang chọn: <strong>{selectedPoint.fullLabel}</strong> ·{' '}
                <strong>
                  {selectedPoint.v.toFixed(trend.spec.digits)} {trend.spec.unit}
                </strong>
              </p>
            )}
          </>
        )}

      </div>
    </section>
  );
}
