import { useState } from 'react';
import { ApiError } from '../../api/index.js';
import { Badge, Button, Dialog, ErrorBanner, Icon } from '../../components/ui/index.js';
import {
  ROUTINE_SCHEMA_VERSION,
  VISIT_STATUS_LABELS,
  VISIT_STATUS_TONES,
  formatOnsetLabel,
  formatVisitTimestamp,
  hasActiveMeasurementRequest,
} from './trackingUtils.js';

const ROUTINE_FIELD_LABELS = {
  time_of_day: 'Thời điểm',
  activity_context: 'Hoàn cảnh',
  self_note: 'Cảm nhận',
};

const ROUTINE_VALUE_LABELS = {
  morning: 'Buổi sáng',
  afternoon: 'Buổi chiều',
  evening: 'Buổi tối',
  resting: 'Đang nghỉ',
  after_activity: 'Sau vận động',
  other: 'Hoàn cảnh khác',
  unknown: 'Chưa rõ',
};

export default function VisitReadyPanel({
  member,
  visit,
  requests = [],
  api,
  onVisitUpdated,
  onReloadVisit,
  onCreateNewVisit,
  onOpenHistory,
}) {
  const [cancelOpen, setCancelOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [isConflict, setIsConflict] = useState(false);

  const isRoutine = visit.questionnaire_version === ROUTINE_SCHEMA_VERSION;
  const activeReqBlocking = hasActiveMeasurementRequest(visit, requests);
  const statusInCancelWindow = ['draft', 'submitted', 'needs_remeasure'].includes(visit.status);
  const canCancel = statusInCancelWindow && !activeReqBlocking;

  async function handleConfirmCancel() {
    if (busy || !canCancel) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      const res = await api.tracking.cancelVisit(visit._id, {
        expectedVersion: visit.version,
      });
      setCancelOpen(false);
      await onVisitUpdated?.(res, 'Đã hủy lần theo dõi.');
    } catch (err) {
      setCancelOpen(false);
      if (err instanceof ApiError && err.isConflict) setIsConflict(true);
      setError(err?.message || 'Chưa hủy được lần theo dõi.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="in-panel" aria-label="Thông tin lần theo dõi hiện tại">
      <div className="panel-head">
        <div>
          <span className="in-strip-eyebrow">
            {isRoutine ? 'Đo định kỳ' : 'Ghi nhận tình trạng'}
          </span>
          <h2>{visit.reason || 'Lần theo dõi'}</h2>
          <p>
            {formatVisitTimestamp(visit.created_at)}
          </p>
        </div>
        <Badge tone={VISIT_STATUS_TONES[visit.status] || 'neutral'}>
          {VISIT_STATUS_LABELS[visit.status] || visit.status}
        </Badge>
      </div>

      <div className="in-form">
        {error && (
          <ErrorBanner
            title={isConflict ? 'Xung đột trạng thái / phiên bản (409)' : 'Không thể hủy lần theo dõi'}
            message={error}
            retryLabel={isConflict && onReloadVisit ? 'Tải lại lượt mới nhất' : undefined}
            onRetry={isConflict && onReloadVisit ? () => void onReloadVisit() : undefined}
          />
        )}

        <dl className="in-review-meta">
          <dt>Thành viên</dt>
          <dd>
            {member.name} ({member.birth})
          </dd>
          {!isRoutine && (
            <>
              <dt>Khởi phát</dt>
              <dd>{formatOnsetLabel(visit.onset)}</dd>
            </>
          )}
        </dl>

        {isRoutine && Object.keys(visit.answers || {}).length > 0 && (
          <div className="in-answer-summary">
            {Object.entries(visit.answers).map(([k, v]) => (
                <div key={k} className="in-answer-row">
                  <span>{ROUTINE_FIELD_LABELS[k] || k}</span>
                  <Badge tone="neutral">
                    {ROUTINE_VALUE_LABELS[v?.value] || String(v?.value || 'Chưa rõ')}
                  </Badge>
                </div>
              ))}
          </div>
        )}

        {activeReqBlocking && (
          <div className="in-error-banner" role="status">
            <div className="in-error-copy">
              <Icon name="alert" size={18} />
              <div>
                <strong>Đang có yêu cầu đo hoạt động trên thiết bị</strong>
                <p>Phải hủy yêu cầu đo đang chờ trên ESP32 trước khi hủy lần theo dõi này.</p>
              </div>
            </div>
          </div>
        )}

        <div className="in-showcase-row">
          <Button variant="dark" onClick={onCreateNewVisit}>
            <Icon name="plus" size={15} /> Tạo lượt theo dõi khác
          </Button>
          {onOpenHistory && (
            <Button variant="outline" onClick={onOpenHistory}>
              Xem lịch sử thành viên
            </Button>
          )}
          {statusInCancelWindow && (
            <Button
              variant="danger"
              disabled={!canCancel || busy}
              onClick={() => setCancelOpen(true)}
            >
              Hủy lần theo dõi
            </Button>
          )}
        </div>
      </div>

      <Dialog
        open={cancelOpen}
        title="Hủy lần theo dõi?"
        onClose={() => setCancelOpen(false)}
      >
        <div className="dialog-copy">
          <p>
            Lượt theo dõi này sẽ chuyển sang trạng thái Đã hủy và vẫn giữ nguyên dữ liệu đã lưu để đối chiếu.
          </p>
          <div className="in-showcase-row">
            <Button variant="outline" onClick={() => setCancelOpen(false)} disabled={busy}>
              Quay lại
            </Button>
            <Button variant="danger" onClick={() => void handleConfirmCancel()} loading={busy}>
              Xác nhận hủy lượt
            </Button>
          </div>
        </div>
      </Dialog>
    </section>
  );
}
