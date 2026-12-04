import { Icon } from '../../components/ui/index.js';
import { getCoachContent } from './measurementUtils.js';

export default function MeasurementCoach({ member, request }) {
  if (!request) return null;
  const coach = getCoachContent(request, member);

  return (
    <section
      className={`in-panel in-coach-card is-${coach.tone}`}
      aria-label="Hướng dẫn thao tác theo pha đo"
    >
      <div className="in-coach-inner">
        <span className="in-coach-icon" aria-hidden="true">
          <Icon name="pulse" size={22} />
        </span>
        <div className="in-coach-body">
          <div className="in-coach-top">
            <span className="in-strip-eyebrow">{coach.eyebrow}</span>
          </div>
          <div role="status" aria-live="polite" aria-atomic="true">
            <h2>{coach.title}</h2>
            <p>{coach.description}</p>
          </div>
        </div>
      </div>
    </section>
  );
}
