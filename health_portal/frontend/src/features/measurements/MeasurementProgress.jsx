import { resolveConfirmedMeasurementState } from '../../api/index.js';
import { Badge, Icon } from '../../components/ui/index.js';
import {
  ERROR_REASON_LABELS,
  REQUEST_STATE_LABELS,
  REQUEST_STATE_TONES,
  computeProgressSteps,
} from './measurementUtils.js';

export default function MeasurementProgress({ request, networkError = false }) {
  if (!request) return null;

  const steps = computeProgressSteps(request);
  const confirmed = resolveConfirmedMeasurementState(request, { networkError });
  const stateLabel = REQUEST_STATE_LABELS[confirmed.state] || confirmed.state;
  const stateTone = REQUEST_STATE_TONES[confirmed.state] || 'neutral';
  const cancelPendingAck = Boolean(request.cancel_requested && confirmed.state !== 'cancelled');
  const reasonCode =
    request.device_reason && request.device_reason !== 'none'
      ? request.device_reason
      : request.outcome || '';
  const reasonLabel = reasonCode ? ERROR_REASON_LABELS[reasonCode] || reasonCode : '';

  return (
    <div className="in-measure-progress">
      <div className="panel-head in-measure-progress-head">
        <div>
          <h3>Tiến trình đo</h3>
        </div>
        <Badge tone={stateTone}>{stateLabel}</Badge>
      </div>

      <ol className="in-progress-steps" aria-label="Các pha thực hiện đo trên ESP32">
        {steps.map((step) => (
          <li key={step.key} className={`in-p-step is-${step.status}`}>
            <span className="in-p-num" aria-hidden="true">
              {step.status === 'done' ? <Icon name="check" size={14} /> : step.index}
            </span>
            <span className="in-p-label">{step.label}</span>
          </li>
        ))}
      </ol>

      {cancelPendingAck && (
        <div className="in-error-banner" role="status">
          <div className="in-error-copy">
            <Icon name="alert" size={18} />
            <div>
              <strong>Đã gửi lệnh hủy — đang chờ ESP32 xác nhận</strong>
              <p>
                Trạng thái hiện giữ ở <em>{stateLabel}</em>. Giao diện chỉ báo &ldquo;Đã hủy&rdquo; sau khi máy chủ và thiết bị xác nhận.
              </p>
            </div>
          </div>
        </div>
      )}

      {confirmed.unconfirmedByNetwork && (
        <div className="in-notice" role="status">
          <span>
            Mất kết nối tạm thời khi kiểm tra tiến trình — vẫn giữ nguyên trạng thái gần nhất để chờ xác minh lại.
          </span>
        </div>
      )}

      {reasonLabel && confirmed.state !== 'completed' && (
        <p className="fine-print">
          Ghi nhận thiết bị: <strong>{reasonLabel}</strong>
        </p>
      )}
    </div>
  );
}
