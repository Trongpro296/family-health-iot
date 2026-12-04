import {
  Badge,
  Button,
  EmptyState,
  ErrorBanner,
  Icon,
  MetricsStrip,
  DetailsPanel,
  Skeleton,
} from '../../components/ui/index.js';
import TrendChart from '../charts/TrendChart.jsx';
import { findDuplicateNameSet, isDuplicateName } from '../members/memberUtils.js';
import { getDisplayableHistoryResults } from '../results/resultsUtils.js';
import {
  VISIT_STATUS_LABELS,
  VISIT_STATUS_TONES,
  formatVisitTimestamp,
  isOpenTrackingVisit,
} from '../tracking/index.js';

export default function OverviewPage({
  members = [],
  activeMember = null,
  activeMemberId = '',
  memberWithLatestMetrics,
  overviewLoading = false,
  overviewError = null,
  historyLoading = false,
  scopedHistoryData = null,
  primaryDevice = null,
  deviceId = 'Chưa có thiết bị',
  memberLimit = 100,
  onSelectMember,
  onStartTrackingForMember,
  onContinueVisit,
  onOpenCreateMember,
  onOpenMembers,
  onOpenHistory,
  onOpenDevices,
  onOpenReminders,
  onRetryOverview,
}) {
  const scopedVisits = scopedHistoryData?.visits || [];
  const openVisits = scopedVisits.filter(isOpenTrackingVisit);
  const urgentActiveVisit =
    openVisits.find(
      (v) =>
        Boolean(v.active_request_id) ||
        v.status === 'waiting_measurement' ||
        v.status === 'evaluating',
    ) || null;
  const displayableTrendResults = getDisplayableHistoryResults(scopedHistoryData?.results || []);
  const duplicateNames = findDuplicateNameSet(members);

  return (
    <div className="in-focus-stack">
      <section className="in-panel" aria-label="Thẻ thành viên gia đình">
        <div className="panel-head">
          <div>
            <span className="in-strip-eyebrow">
              Gia đình của bạn
            </span>
            <h2>Hôm nay, ai cần theo dõi?</h2>

          </div>
          <div className="in-showcase-row">
            <Button variant="outline" onClick={onOpenCreateMember}>
              <Icon name="plus" size={15} /> Thêm thành viên
            </Button>
            <Button variant="text" onClick={onOpenMembers}>
              Quản lý hồ sơ <Icon name="arrow" size={15} />
            </Button>
          </div>
        </div>

        <div className="in-showcase-pad">
          {overviewError && (
            <ErrorBanner
              title="Chưa tải được danh sách thành viên"
              message={overviewError.message}
              onRetry={onRetryOverview}
            />
          )}

          {overviewLoading ? (
            <Skeleton rows={3} label="Đang tải danh sách thành viên…" />
          ) : members.length === 0 ? (
            <EmptyState
              icon="users"
              title="Chưa có thành viên gia đình"
              description="Tạo hồ sơ đầu tiên và xác nhận đồng ý lưu thông tin để bắt đầu theo dõi."
              actionLabel="Thêm thành viên mới"
              onAction={onOpenCreateMember}
            />
          ) : (
            <div className="in-member-card-grid">
              {members.map((m) => {
                const isSelected = m.id === activeMemberId;
                const isDup = isDuplicateName(m, duplicateNames);
                const hasLastMeasured = Boolean(m.date && m.date !== 'Chưa có lần đo');
                return (
                  <article
                    key={m.id}
                    className={`in-member-quick-card ${isSelected ? 'is-selected' : ''}`}
                  >
                    <div
                      className="in-member-card-select"
                      role="button"
                      tabIndex={0}
                      aria-pressed={isSelected}
                      onClick={() => onSelectMember?.(m.id)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault();
                          onSelectMember?.(m.id);
                        }
                      }}
                    >
                      <div className="in-member-quick-head">
                        <span className="avatar">{m.initials}</span>
                        <div className="in-member-quick-badges">
                          {isDup && <Badge tone="warning">Trùng tên</Badge>}
                          {isSelected && <Badge tone="techOk">Đang chọn</Badge>}
                        </div>
                      </div>
                      <h3 className="in-wrap-anywhere">{m.name}</h3>
                      <p className="in-member-quick-meta">
                        {m.birth}
                      </p>
                      <p className="in-member-quick-time">
                        {hasLastMeasured
                          ? `Đo gần nhất: ${m.date}${m.time && m.time !== '—' ? ` · ${m.time}` : ''}`
                          : 'Chưa có lần đo hoàn tất'}
                      </p>
                    </div>

                    <div className="in-member-quick-foot">
                      <Button
                        variant={isSelected ? 'dark' : 'outline'}
                        full
                        onClick={() => onStartTrackingForMember?.(m.id)}
                      >
                        {isSelected ? 'Mở lần theo dõi' : 'Chọn để theo dõi'}{' '}
                        <Icon name="arrow" size={14} />
                      </Button>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {activeMember && openVisits.length > 0 && (
        <section className="in-panel" aria-label="Tiếp tục lần theo dõi đang mở">
          <div className="panel-head">
            <div>
              <span className="in-strip-eyebrow">Tiếp tục theo dõi</span>
              <h2>Lần theo dõi đang mở của {activeMember.name}</h2>
              <p>
                {urgentActiveVisit
                  ? 'Mở lượt để xem tiến trình đo.'
                  : `Có ${openVisits.length} lượt có thể tiếp tục trực tiếp mà không tạo mới.`}
              </p>
            </div>
            <Badge tone={urgentActiveVisit ? 'warning' : 'info'}>
              {urgentActiveVisit ? 'Đang có lệnh đo' : `${openVisits.length} lượt mở`}
            </Badge>
          </div>

          <div className="in-showcase-pad">
            <div className="in-visit-list">
              {openVisits.slice(0, 3).map((v) => {
                const hasRunningReq =
                  Boolean(v.active_request_id) ||
                  v.status === 'waiting_measurement' ||
                  v.status === 'evaluating';
                return (
                  <div key={v._id} className={`in-open-visit-row ${hasRunningReq ? 'is-urgent' : ''}`}>
                    <div>
                      <div className="in-visit-item-top">
                        <strong>{v.reason || 'Lần theo dõi'}</strong>
                        <Badge tone={VISIT_STATUS_TONES[v.status] || 'neutral'}>
                          {VISIT_STATUS_LABELS[v.status] || v.status}
                        </Badge>
                      </div>
                      <div className="in-visit-item-meta">
                        {formatVisitTimestamp(v.updated_at || v.created_at)}
                        {hasRunningReq ? ' · Đang gắn yêu cầu đo trên thiết bị' : ''}
                      </div>
                    </div>
                    <Button
                      variant={hasRunningReq ? 'dark' : 'outline'}
                      onClick={() => onContinueVisit?.(v._id)}
                    >
                      Tiếp tục lần theo dõi <Icon name="arrow" size={14} />
                    </Button>
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      )}

      {members.length >= memberLimit && <p className="fine-print">Đang hiển thị tối đa {memberLimit} thành viên.</p>}

      <div className="in-overview-dashboard">
        <div className="dashboard-right">
          <section className="in-panel recent-card">
            <div className="panel-head">
              <h2>Lần đo gần nhất</h2>
              <span className="subtle-dot" />
            </div>
            <div className="recent-person">
              <span className="avatar large">{memberWithLatestMetrics.initials}</span>
              <h3 className="in-wrap-anywhere">{memberWithLatestMetrics.name}</h3>
              <p>
                {memberWithLatestMetrics.date}
                {memberWithLatestMetrics.time !== '—' ? ` · ${memberWithLatestMetrics.time}` : ''}
              </p>
            </div>
            {displayableTrendResults.length > 0 && <MetricsStrip member={memberWithLatestMetrics} />}
            <p className="measurement-note">
              Nhịp mạch và SpO₂ là giá trị ước tính. Nhiệt độ bề mặt không thay thế thân nhiệt.
            </p>
            <div className="in-showcase-pad">
              {displayableTrendResults.length > 0 ? (
                <Button variant="outline" full onClick={onOpenHistory}>Xem kết quả <Icon name="arrow" size={15} /></Button>
              ) : (
                <Button variant="dark" full disabled={!activeMember} onClick={() => onStartTrackingForMember?.(activeMemberId)}>Đo lần đầu <Icon name="arrow" size={15} /></Button>
              )}
            </div>
          </section>

          <section className="in-panel">
            <div className="panel-head">
              <h2>Thiết bị đo gia đình</h2>

            </div>
            <div className="in-showcase-pad">
              <p className="fine-print">
                {primaryDevice
                  ? `${deviceId} · ${primaryDevice.mode || 'Chưa rõ chế độ'}`
                  : 'Chưa có thiết bị trong không gian'}
              </p>
              <Button variant="text" onClick={onOpenDevices}>
                Mở kiểm tra thiết bị <Icon name="arrow" size={15} />
              </Button>
            </div>
          </section>

          <section className="in-panel">
            <div className="panel-head">
              <h2>Lịch nhắc sắp tới</h2>
              <Icon name="clock" />
            </div>
            <div className="reminder-row">
              <strong>{memberWithLatestMetrics.reminder?.enabled ? memberWithLatestMetrics.reminder.time : '—'}</strong>
              <div>
                <b className="in-wrap-anywhere">{memberWithLatestMetrics.name}</b>
                <span>
                  {memberWithLatestMetrics.reminder
                    ? memberWithLatestMetrics.reminder.enabled
                      ? 'Đang bật · UTC+7'
                      : 'Đang tắt'
                    : 'Chưa cấu hình lịch nhắc'}
                </span>
              </div>
            </div>
            <div className="in-showcase-pad">
              <Button variant="text" onClick={onOpenReminders}>
                Quản lý lịch nhắc <Icon name="arrow" size={15} />
              </Button>
            </div>
          </section>
        </div>
        <DetailsPanel summary="Xu hướng các lần đo">
          <section className="in-panel">
            <div className="panel-head">
              <div>
                <h2>Chỉ số qua các lần đo</h2>
                <p>
                  {activeMember
                    ? activeMember.name
                    : 'Chọn thành viên để xem xu hướng'}
                </p>
              </div>
              <select
                aria-label="Thành viên biểu đồ"
                value={activeMemberId}
                onChange={(e) => onSelectMember?.(e.target.value)}
              >
                {members.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name} ({m.birth})
                  </option>
                ))}
              </select>
            </div>
            {historyLoading ? (
              <div className="in-showcase-pad">
                <Skeleton rows={2} label="Đang tải dữ liệu của thành viên…" />
              </div>
            ) : displayableTrendResults.length === 0 ? (
              <div className="empty-chart">
                Chưa có dữ liệu đo đủ chuẩn của thành viên này.
              </div>
            ) : (
              <div className="in-showcase-pad">
                <TrendChart results={displayableTrendResults} memberName={activeMember?.name || ''} />
              </div>
            )}
          </section>
        </DetailsPanel>
      </div>
    </div>
  );
}
