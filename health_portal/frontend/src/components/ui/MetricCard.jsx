import Badge from './Badge.jsx';
import Button from './Button.jsx';
import Skeleton from './Skeleton.jsx';

const METRIC_META = {
  bpm: {
    label: 'Nhịp mạch',
    unit: 'bpm',
    digits: 0,
    accentClass: 'is-pulse',
  },
  spo2: {
    label: 'SpO₂',
    unit: '%',
    digits: 1,
    accentClass: 'is-oxygen',
  },
  surface_temperature: {
    label: 'Nhiệt bề mặt',
    unit: '°C',
    digits: 1,
    accentClass: 'is-temperature',
  },
};

function formatNumericValue(raw, digits) {
  if (raw === null || raw === undefined || raw === '' || raw === '—') return '—';
  const num = Number(raw);
  if (!Number.isFinite(num)) return '—';
  return digits > 0 ? num.toFixed(digits) : String(Math.round(num));
}

export default function MetricCard({
  metricKey = 'bpm',
  label,
  unit,
  value,
  reading,
  observedTemp,
  status = 'ready',
  errorMessage = '',
  onRetry,
  className = '',
}) {
  const meta = METRIC_META[metricKey] || METRIC_META.bpm;
  const displayLabel = label || meta.label;
  const displayUnit = unit || meta.unit;

  if (status === 'loading') {
    return (
      <section className={['in-metric-card', meta.accentClass, className].filter(Boolean).join(' ')}>
        <Skeleton rows={2} label={`Đang tải ${displayLabel}…`} />
      </section>
    );
  }

  if (status === 'error') {
    return (
      <section className={['in-metric-card', meta.accentClass, className].filter(Boolean).join(' ')}>
        <div className="in-metric-card-top">
          <span>{displayLabel}</span>
          <Badge tone="error">Lỗi đọc dữ liệu</Badge>
        </div>
        <p className="fine-print">{errorMessage || 'Chưa tải được chỉ số từ phiên.'}</p>
        {onRetry && (
          <Button variant="outline" onClick={onRetry}>
            Thử tải lại
          </Button>
        )}
      </section>
    );
  }

  const hasReading = reading && typeof reading === 'object';
  const techValid = hasReading ? reading.technical_valid === true : undefined;
  const isUnstableTemp =
    metricKey === 'surface_temperature' &&
    techValid === false &&
    observedTemp &&
    Number(observedTemp.count) > 0 &&
    observedTemp.value !== null &&
    observedTemp.value !== undefined;

  let formatted;
  let caption;
  let badge = null;

  if (status === 'empty') {
    formatted = '—';
    caption = 'Chưa có kết quả gắn với lượt này';
  } else if (isUnstableTemp) {
    formatted = formatNumericValue(observedTemp.value, meta.digits);
    caption = '';
  } else if (hasReading) {
    if (techValid === true) {
      formatted = formatNumericValue(reading.value, meta.digits);
      caption = formatted === '—' ? 'Thiếu dữ liệu đo' : 'Kết quả kỹ thuật từ lượt đã lưu';
    } else {
      formatted = '—';
      caption = 'Chưa đủ chất lượng hoặc thiếu dữ liệu';
      badge = <Badge tone="warning">Chưa đủ chất lượng</Badge>;
    }
  } else {
    formatted = formatNumericValue(value, meta.digits);
    caption =
      formatted === '—' ? 'Chưa đủ chất lượng hoặc thiếu dữ liệu' : 'Giá trị ước tính tại gia';
  }

  return (
    <section className={['in-metric-card', meta.accentClass, className].filter(Boolean).join(' ')}>
      <div className="in-metric-card-top">
        <span>{displayLabel}</span>
        {badge}
      </div>
      <strong className="in-metric-value">
        {formatted}{' '}
        <small>{formatted === '—' ? '' : displayUnit}</small>
      </strong>
      <small className="in-metric-caption">{caption}</small>
    </section>
  );
}

export function MetricsStrip({ member }) {
  const pulse = member?.pulse ?? '—';
  const oxygen = member?.oxygen ?? '—';
  const temp = member?.temp ?? '—';
  const items = [
    ['Nhịp mạch', pulse, 'bpm'],
    ['SpO₂', oxygen, '%'],
    ['Nhiệt bề mặt', temp, '°C'],
  ];
  return (
    <div className="in-metrics">
      {items.map(([lbl, val, u]) => (
        <div key={lbl}>
          <span>{lbl}</span>
          <strong>
            {val} <small>{val === '—' ? '' : u}</small>
          </strong>
        </div>
      ))}
    </div>
  );
}
