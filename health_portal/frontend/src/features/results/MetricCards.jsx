import { Icon } from '../../components/ui/index.js';
import { getMetricReading } from './resultsUtils.js';

const METRIC_SPECS = [
  { key: 'bpm', label: 'Nhịp mạch ước tính', icon: 'pulse', tone: 'rose' },
  { key: 'spo2', label: 'SpO₂ ước tính', icon: 'oxygen', tone: 'violet' },
  { key: 'surface_temperature', label: 'Nhiệt độ bề mặt', icon: 'temp', tone: 'peach' },
];

export default function MetricCards({ result }) {
  return (
    <div className="in-results-cards-wrap">
      <div className="in-reading-grid">
        {METRIC_SPECS.map((spec) => {
          const reading = getMetricReading(result, spec.key);
          return (
            <article
              key={spec.key}
              className={`in-reading-card is-${spec.tone}`}
            >
              <div className="in-reading-head">
                <span className="in-reading-icon" aria-hidden="true">
                  <Icon name={spec.icon} size={18} />
                </span>
                <span className="in-reading-label">{spec.label}</span>
              </div>

              <div className="in-reading-value">
                <strong>{reading.formatted}</strong>
                {reading.hasValue && <small>{reading.unit}</small>}
              </div>

              {!reading.hasValue && <p className="in-reading-note">
                {reading.noteText}
              </p>}
            </article>
          );
        })}
      </div>
    </div>
  );
}
