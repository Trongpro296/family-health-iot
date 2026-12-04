import { memo, useMemo } from 'react';
import { SVG_SIGNAL_DIMS, buildSegmentedPath } from './chartUtils.js';

function SignalChart({
  title,
  series = [],
  color = '#3979d9',
  unit = 'ADC',
  xLabel = 'Thời gian (giây)',
  digits = 0,
}) {
  const layout = useMemo(() => buildSegmentedPath(series, SVG_SIGNAL_DIMS), [series]);

  return (
    <article className="in-signal-card">
      <div className="in-signal-head">
        <h3>{title}</h3>
        <span className="in-chart-unit">{unit}</span>
      </div>

      {layout.validPoints.length === 0 ? (
        <p className="fine-print">Chưa có dữ liệu hợp lệ cho kênh này.</p>
      ) : (
        <div className="in-chart-scroll" tabIndex={0} role="region" aria-label={`${title}, cuộn ngang để xem đầy đủ`}>
        <svg
          className="in-signal-svg"
          viewBox={`0 0 ${SVG_SIGNAL_DIMS.width} ${SVG_SIGNAL_DIMS.height}`}
          role="img"
          aria-label={`${title} theo ${xLabel}`}
        >
          <title>{`${title} · dữ liệu gốc đã lưu (${unit})`}</title>
          {layout.yTicks.map((tick, idx) => (
            <g key={idx}>
              <line
                x1={SVG_SIGNAL_DIMS.padLeft}
                x2={SVG_SIGNAL_DIMS.width - SVG_SIGNAL_DIMS.padRight}
                y1={tick.y}
                y2={tick.y}
                className="in-chart-grid"
              />
              <text x={SVG_SIGNAL_DIMS.padLeft - 6} y={tick.y + 4} textAnchor="end">
                {tick.value.toFixed(digits)}
              </text>
            </g>
          ))}
          {layout.xTicks.map((tick, idx) => (
            <text key={idx} x={tick.x} y={SVG_SIGNAL_DIMS.height - 25} textAnchor="middle">
              {tick.value.toFixed(1)}
            </text>
          ))}
          <path d={layout.path} fill="none" stroke={color} strokeWidth="1.6" />
          <text
            x={(SVG_SIGNAL_DIMS.padLeft + (SVG_SIGNAL_DIMS.width - SVG_SIGNAL_DIMS.padRight)) / 2}
            y={SVG_SIGNAL_DIMS.height - 4}
            textAnchor="middle"
          >
            {xLabel}
          </text>
        </svg>
        </div>
      )}
    </article>
  );
}

export default memo(SignalChart);
