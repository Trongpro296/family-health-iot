import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { queryKeys } from '../../app/queryClient.js';
import {
  Button,
  EmptyState,
  ErrorBanner,
  Field,
  Icon,
  Pagination,
  Skeleton,
} from '../../components/ui/index.js';
import TrendChart from '../charts/TrendChart.jsx';
import ResultDetail from './ResultDetail.jsx';
import {
  RESULTS_PAGE_SIZE,
  getDisplayableHistoryResults,
  filterHistoryByVnDateRange,
  formatVnDateTime,
  getMetricReading,
  paginateResults,
  parseHistoryFilters,
  selectPreferredResultForVisit,
  toVnDateKey,
} from './resultsUtils.js';

export default function MemberHistoryPage({
  member,
  members = [],
  activeResultId = '',
  searchParams,
  setSearchParams,
  api,
  sessionGeneration,
  siteId,
  onSelectMember,
  onOpenResult,
  onClearResult,
  onOpenTrackingVisit,
  onOpenTracking,
  onOpenMembers,
  onNotify,
}) {
  const queryClient = useQueryClient();
  const [dateError, setDateError] = useState('');

  const memberId = member?.id || '';
  const { from, to, page } = parseHistoryFilters(searchParams);

  const historyQuery = useQuery({
    queryKey: queryKeys.memberHistory(sessionGeneration, siteId, memberId, {}),
    queryFn: ({ signal }) => api.family.getHistory(memberId, { signal }),
    enabled: Boolean(api && memberId),
  });

  const historyData =
    historyQuery.data?.patient_id === memberId ? historyQuery.data : null;

  const visitsMap = new Map((historyData?.visits || []).map((v) => [v._id, v]));
  const allResults = getDisplayableHistoryResults(historyData?.results || []);
  const filteredResults = filterHistoryByVnDateRange(allResults, from, to);
  const pagination = paginateResults(filteredResults, page, RESULTS_PAGE_SIZE);

  // Strict scope invariant: never retain a selected detail that falls outside the
  // active date range or belongs to another member.
  const selectedHistoryRow = activeResultId
    ? filteredResults.find((r) => r._id === activeResultId) || null
    : null;
  const outOfRangeOrForeignSelection = Boolean(
    activeResultId && historyData && !selectedHistoryRow,
  );

  const selectedAssessmentId = selectedHistoryRow?.assessment_id || '';

  // Requirement 4: When opening a result, take assessment_id from family history,
  // then load the exact visit and /api/results?assessment_id=... to inspect live
  // raw_available & assignment state (never deduce waveform readiness solely from history metadata).
  const detailVisitQuery = useQuery({
    queryKey: queryKeys.visitDetail(sessionGeneration, siteId, memberId, selectedAssessmentId),
    queryFn: ({ signal }) => api.tracking.getVisit(selectedAssessmentId, { signal }),
    enabled: Boolean(api && memberId && selectedAssessmentId),
  });

  const detailResultsQuery = useQuery({
    queryKey: queryKeys.visitResults(sessionGeneration, siteId, memberId, selectedAssessmentId),
    queryFn: ({ signal }) => api.results.listResults(selectedAssessmentId, { signal }),
    enabled: Boolean(api && memberId && selectedAssessmentId),
  });

  const detailVisit =
    detailVisitQuery.data?.visit?.patient_id === memberId
      ? detailVisitQuery.data.visit
      : null;

  const scopedDetailResults = (detailResultsQuery.data?.results || []).filter(
    (r) =>
      (!r.patient_id || r.patient_id === memberId) &&
      (!r.assessment_id || r.assessment_id === selectedAssessmentId),
  );
  const resolvedDetailResult =
    selectPreferredResultForVisit(scopedDetailResults, selectedHistoryRow?._id) ||
    selectedHistoryRow;

  const maxVnDate = toVnDateKey(historyData?.server_time) || undefined;

  function handleUpdateFilters(nextFrom, nextTo, nextPage = 1) {
    if (nextFrom && nextTo && nextFrom > nextTo) {
      setDateError('Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.');
      return;
    }
    setDateError('');
    const params = new URLSearchParams();
    if (nextFrom) params.set('from', nextFrom);
    if (nextTo) params.set('to', nextTo);
    if (nextPage > 1) params.set('page', String(nextPage));
    setSearchParams(params, { replace: true });
  }

  async function handleJournalSaved(res, message) {
    if (!memberId || !selectedAssessmentId) return;
    if (res?.visit) {
      queryClient.setQueryData(
        queryKeys.visitDetail(sessionGeneration, siteId, memberId, selectedAssessmentId),
        res,
      );
    }
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: queryKeys.memberHistory(sessionGeneration, siteId, memberId, {}),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.memberVisits(sessionGeneration, siteId, memberId),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
      }),
    ]);
    onNotify?.(message);
  }

  if (!member) {
    return (
      <section className="in-panel narrow">
        <EmptyState
          icon="users"
          title="Chưa chọn thành viên gia đình"
          description="Mở danh sách thành viên để chọn đúng hồ sơ xem lịch sử theo dõi."
          actionLabel="Mở danh sách thành viên"
          onAction={onOpenMembers}
        />
      </section>
    );
  }

  return (
    <div key={memberId} className="in-focus-stack">
      {selectedHistoryRow && (
        detailVisitQuery.isLoading || detailResultsQuery.isLoading ? (
          <section className="in-panel">
            <div className="panel-head">
              <h2>Đang tải chi tiết phiên đo…</h2>
              <Button variant="outline" onClick={() => onClearResult?.(searchParams?.toString())}>
                ← Quay lại danh sách
              </Button>
            </div>
            <div className="in-showcase-pad">
              <Skeleton rows={4} label="Đang tải dữ liệu đầy đủ từ lượt và kết quả…" />
            </div>
          </section>
        ) : detailVisitQuery.error || detailResultsQuery.error ? (
          <section className="in-panel">
            <div className="in-showcase-pad">
              <ErrorBanner
                message={
                  detailVisitQuery.error?.message ||
                  detailResultsQuery.error?.message ||
                  'Chưa tải được chi tiết phiên đo.'
                }
                onRetry={() => {
                  void detailVisitQuery.refetch();
                  void detailResultsQuery.refetch();
                }}
              />
              <Button variant="outline" onClick={() => onClearResult?.(searchParams?.toString())}>
                ← Quay lại danh sách
              </Button>
            </div>
          </section>
        ) : (
          <ResultDetail
            key={`${selectedHistoryRow._id}-detail`}
            member={member}
            visit={detailVisit || visitsMap.get(selectedAssessmentId) || null}
            result={resolvedDetailResult}
            api={api}
            sessionGeneration={sessionGeneration}
            siteId={siteId}
            hasActiveRequest={Boolean(detailVisit?.active_request_id)}
            onOpenTrackingVisit={(visitId) => onOpenTrackingVisit?.(visitId)}
            onBackToList={() => onClearResult?.(searchParams?.toString())}
            onJournalSaved={handleJournalSaved}
            onReloadVisit={() => detailVisitQuery.refetch()}
          />
        )
      )}

      {outOfRangeOrForeignSelection && (
        <section className="in-panel" role="status">
          <div className="in-showcase-pad">
            <div className="in-notice">
              <span>
                Phiên kết quả đang mở nằm ngoài khoảng ngày đang lọc, không thuộc thành viên hiện tại hoặc chưa đủ ba chỉ số.
              </span>
            </div>
            <Button variant="outline" onClick={() => onClearResult?.(searchParams?.toString())}>
              Quay lại danh sách đang lọc
            </Button>
          </div>
        </section>
      )}

      {!historyQuery.isLoading && !historyQuery.error && (
        <TrendChart results={filteredResults} memberName={member.name} />
      )}

      <section className="in-panel" aria-label="Lịch sử đo của thành viên">
        <div className="panel-head">
          <div>
            <h2>Lịch sử kết quả &amp; theo dõi</h2>
            <p>
              {filteredResults.length}{' '}
              kết quả {from || to ? 'trong khoảng lọc' : 'đã lưu'}
            </p>
          </div>
          <div className="in-history-head-actions">
            <select
              aria-label="Thành viên lịch sử"
              value={memberId}
              onChange={(e) => onSelectMember?.(e.target.value)}
            >
              {members.map((m) => (
                <option value={m.id} key={m.id}>
                  {m.name} ({m.birth})
                </option>
              ))}
            </select>
            <Button variant="text" onClick={() => void historyQuery.refetch()}>
              Tải lại
            </Button>
          </div>
        </div>

        <div className="in-showcase-pad">
          {historyData?.truncated && (
            <div className="in-notice" role="status">
              <span>
                Lịch sử đang hiển thị trong giới hạn tối đa {historyData.limit_visits ?? 100} lượt /{' '}
                {historyData.limit_results ?? 500} kết quả gần nhất từ máy chủ.
              </span>
            </div>
          )}

          <div className="in-history-filter-bar" role="group" aria-label="Lọc kết quả theo ngày">
            <Field
              label="Từ ngày (UTC+7)"
              optional
              renderControl={(props) => (
                <input
                  {...props}
                  type="date"
                  value={from}
                  max={maxVnDate}
                  onChange={(e) => handleUpdateFilters(e.target.value, to, 1)}
                />
              )}
            />
            <Field
              label="Đến ngày (UTC+7)"
              optional
              renderControl={(props) => (
                <input
                  {...props}
                  type="date"
                  value={to}
                  max={maxVnDate}
                  onChange={(e) => handleUpdateFilters(from, e.target.value, 1)}
                />
              )}
            />
            {(from || to) && (
              <Button variant="outline" onClick={() => handleUpdateFilters('', '', 1)}>
                Xóa bộ lọc ngày
              </Button>
            )}
          </div>

          {dateError && (
            <p className="in-field-error" role="alert">
              {dateError}
            </p>
          )}
        </div>

        {historyQuery.isLoading ? (
          <div className="in-showcase-pad">
            <Skeleton rows={4} label="Đang tải lịch sử…" />
          </div>
        ) : historyQuery.error ? (
          <div className="in-showcase-pad">
            <ErrorBanner
              message={historyQuery.error.message}
              onRetry={() => void historyQuery.refetch()}
            />
          </div>
        ) : pagination.total === 0 ? (
          <EmptyState
            icon="pulse"
            title={from || to ? 'Không có kết quả đủ chỉ số trong khoảng ngày này' : 'Chưa có phiên đo đủ ba chỉ số'}
            description={
              from || to
                ? 'Thử mở rộng khoảng ngày lọc hoặc xóa bộ lọc để xem các kết quả đã lưu.'
                : 'Chọn Lần theo dõi để đo mới hoặc đo lại phiên còn thiếu chỉ số.'
            }
            actionLabel={from || to ? 'Xóa bộ lọc ngày' : 'Đến Lần theo dõi'}
            onAction={() => (from || to ? handleUpdateFilters('', '', 1) : onOpenTracking?.())}
          />
        ) : (
          <>
            <div className="in-table-scroll" tabIndex={0} role="region" aria-label="Danh sách kết quả, cuộn ngang để xem đầy đủ">
              <table className="in-history-table">
                <caption className="in-sr-only">Kết quả đã lưu của thành viên đang chọn, tối đa 5 phiên mỗi trang</caption>
                <thead>
                  <tr>
                    <th>Thời gian &amp; lượt</th>
                    <th>Nhịp mạch</th>
                    <th>SpO₂</th>
                    <th>Nhiệt bề mặt</th>
                    <th><span className="in-sr-only">Thao tác</span></th>
                  </tr>
                </thead>
                <tbody>
                  {pagination.items.map((row) => {
                    const { date, time } = formatVnDateTime(row.computed_at);
                    const visit = visitsMap.get(row.assessment_id);
                    const bpm = getMetricReading(row, 'bpm');
                    const spo2 = getMetricReading(row, 'spo2');
                    const temp = getMetricReading(row, 'surface_temperature');
                    const chosen = selectedHistoryRow?._id === row._id;

                    return (
                      <tr key={row._id} className={chosen ? 'row-selected' : ''}>
                        <td data-label="Thời gian & lượt">
                          <strong>{date}</strong>
                          <small className="cell-sub">
                            {time}
                            {visit?.reason ? ` · ${visit.reason}` : ''}
                          </small>
                        </td>
                        <td data-label="Nhịp mạch">
                          {bpm.formatted} {bpm.hasValue && <small>bpm</small>}
                        </td>
                        <td data-label="SpO₂">
                          {spo2.formatted} {spo2.hasValue && <small>%</small>}
                        </td>
                        <td data-label="Nhiệt bề mặt">
                          {temp.formatted} {temp.hasValue && <small>°C</small>}
                        </td>
                        <td data-label="Thao tác">
                          <Button
                            variant="text"
                            onClick={() => {
                              onOpenResult?.(row._id, searchParams?.toString());
                              document.getElementById('content')?.scrollIntoView?.({ block: 'start' });
                            }}
                          >
                            Xem <Icon name="chevron" size={14} />
                          </Button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            <div className="in-showcase-pad">
              
            </div>

            <Pagination
              page={pagination.page}
              pageSize={pagination.pageSize}
              total={pagination.total}
              onPageChange={(nextPage) => handleUpdateFilters(from, to, nextPage)}
            />
          </>
        )}
      </section>
    </div>
  );
}
