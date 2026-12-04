import { Badge, Button, EmptyState, ErrorBanner, Icon, Skeleton } from '../../components/ui/index.js';
import {
  ROUTINE_SCHEMA_VERSION,
  VISIT_STATUS_LABELS,
  VISIT_STATUS_TONES,
  formatVisitTimestamp,
  isOpenTrackingVisit,
} from './trackingUtils.js';

export default function RecentTrackingList({
  visits = [],
  activeVisitId = '',
  isLoading = false,
  errorMessage = '',
  onRefresh,
  onSelectVisit,
}) {
  return (
    <section className="in-panel" aria-label="Các lần theo dõi của thành viên">
      <div className="panel-head">
        <div>
          <h2>
            Các lần theo dõi <span className="count">{visits.length}</span>
          </h2>
        </div>
        {onRefresh && (
          <Button variant="text" onClick={onRefresh}>
            Tải lại
          </Button>
        )}
      </div>

      {errorMessage && (
        <div className="in-showcase-pad">
          <ErrorBanner message={errorMessage} onRetry={onRefresh} />
        </div>
      )}

      {isLoading ? (
        <div className="in-showcase-pad">
          <Skeleton rows={3} label="Đang tải danh sách lần theo dõi…" />
        </div>
      ) : visits.length === 0 ? (
        <EmptyState
          icon="pulse"
          title="Chưa có lần theo dõi"
          description="Chọn Đo định kỳ hoặc Ghi nhận tình trạng ở bên cạnh để tạo lần theo dõi đầu tiên."
        />
      ) : (
        <div className="in-visit-list in-showcase-pad">
          {visits.map((v) => {
            const isRoutine = v.questionnaire_version === ROUTINE_SCHEMA_VERSION;
            const statusLabel = VISIT_STATUS_LABELS[v.status] || v.status;
            const statusTone = VISIT_STATUS_TONES[v.status] || 'neutral';
            const selected = activeVisitId === v._id;
            const open = isOpenTrackingVisit(v);

            return (
              <button
                key={v._id}
                type="button"
                className={`in-visit-item ${selected ? 'is-selected' : ''}`}
                onClick={() => onSelectVisit?.(v._id)}
                aria-current={selected ? 'true' : undefined}
              >
                <div className="in-visit-item-top">
                  <strong className="in-wrap-anywhere">{v.reason || 'Lần theo dõi'}</strong>
                  <Badge tone={statusTone}>{statusLabel}</Badge>
                </div>
                <div className="in-visit-item-meta">
                  <span>
                    
                    {isRoutine ? 'Đo định kỳ' : 'Ghi nhận tình trạng'}
                  </span>
                  <span>{formatVisitTimestamp(v.created_at)}</span>
                </div>
                <div className="in-visit-item-foot">
                  <span>{open ? 'Có thể tiếp tục' : 'Đã đóng'}</span>
                  <Icon name="chevron" size={14} />
                </div>
              </button>
            );
          })}
        </div>
      )}
    </section>
  );
}
