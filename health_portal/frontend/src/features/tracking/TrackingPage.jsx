import { useCallback, useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { TERMINAL_MEASUREMENT_STATES } from '../../api/index.js';
import { queryKeys } from '../../app/queryClient.js';
import { Button, EmptyState, ErrorBanner, Field, Skeleton } from '../../components/ui/index.js';
import { MeasurementFocus } from '../measurements/index.js';
import IntakeCreateForm from './IntakeCreateForm.jsx';
import IntakeEditor from './IntakeEditor.jsx';
import RecentTrackingList from './RecentTrackingList.jsx';
import RoutineForm from './RoutineForm.jsx';
import VisitReadyPanel from './VisitReadyPanel.jsx';
import { INTAKE_SCHEMA_VERSION } from './trackingUtils.js';

export default function TrackingPage({
  member,
  members = [],
  activeVisitId = '',
  api,
  intents,
  sessionGeneration,
  siteId,
  isDemo = false,
  controlEnabled = false,
  isAuthenticated = true,
  pollingIntervalMs,
  onSelectMember,
  onOpenVisit,
  onClearVisit,
  onOpenMembers,
  onOpenHistory,
  onRefreshMember,
  onNotify,
}) {
  const queryClient = useQueryClient();
  const [mode, setMode] = useState('routine');

  const visitsQuery = useQuery({
    queryKey: queryKeys.memberVisits(sessionGeneration, siteId, member?.id || ''),
    queryFn: ({ signal }) => api.tracking.listVisits(member.id, { signal }),
    enabled: Boolean(api && member?.id),
  });

  const visitDetailQuery = useQuery({
    queryKey: queryKeys.visitDetail(sessionGeneration, siteId, member?.id || '', activeVisitId),
    queryFn: ({ signal }) => api.tracking.getVisit(activeVisitId, { signal }),
    enabled: Boolean(api && member?.id && activeVisitId),
  });

  const measurementsQuery = useQuery({
    queryKey: queryKeys.visitMeasurements(sessionGeneration, siteId, member?.id || '', activeVisitId),
    queryFn: ({ signal }) => api.measurements.listMeasurements(activeVisitId, { signal }),
    enabled: Boolean(api && member?.id && activeVisitId),
  });

  const rawVisit = visitDetailQuery.data?.visit || null;
  const activeVisit = rawVisit && member && rawVisit.patient_id === member.id ? rawVisit : null;
  const evaluation = activeVisit ? visitDetailQuery.data?.evaluation || null : null;
  const schemaVersion = activeVisit?.questionnaire_version || INTAKE_SCHEMA_VERSION;
  const isMeasurementEligible = Boolean(
    activeVisit &&
      activeVisit.status !== 'draft' &&
      !['cancelled', 'out_of_scope'].includes(activeVisit.status),
  );

  const visitDevicesQuery = useQuery({
    queryKey: queryKeys.devices(sessionGeneration, siteId, activeVisitId || null),
    queryFn: ({ signal }) => api.devices.listDevices(activeVisitId || null, { signal }),
    enabled: Boolean(api && member?.id && isMeasurementEligible),
  });

  const visitResultsQuery = useQuery({
    queryKey: queryKeys.visitResults(sessionGeneration, siteId, member?.id || '', activeVisitId),
    queryFn: ({ signal }) => api.results.listResults(activeVisitId, { signal }),
    enabled: Boolean(
      api &&
        member?.id &&
        activeVisitId &&
        (activeVisit?.status === 'completed' || activeVisit?.status === 'needs_remeasure'),
    ),
  });

  const questionnaireQuery = useQuery({
    queryKey: queryKeys.questionnaire(sessionGeneration, siteId, schemaVersion),
    queryFn: ({ signal }) => api.tracking.getQuestionnaire(schemaVersion, { signal }),
    enabled: Boolean(api && member?.id && (activeVisit?.status === 'draft' || mode === 'intake')),
  });

  const memberId = member?.id || '';
  const activeVisitStatus = activeVisit?.status || '';

  const handlePollRefresh = useCallback(
    async ({ includeDevices = true, includeResults = true } = {}) => {
      if (!memberId || !activeVisitId) return;
      const jobs = [visitDetailQuery.refetch(), measurementsQuery.refetch()];
      if (includeDevices) {
        jobs.push(visitDevicesQuery.refetch());
      }
      if (includeResults && (activeVisitStatus === 'completed' || activeVisitStatus === 'needs_remeasure')) {
        jobs.push(visitResultsQuery.refetch());
      }
      const settled = await Promise.all(jobs);
      const refreshedReqs = settled[1]?.data?.requests || [];
      const latestReq = refreshedReqs[0];
      if (latestReq && TERMINAL_MEASUREMENT_STATES.has(latestReq.state)) {
        await Promise.all([
          queryClient.invalidateQueries({
            queryKey: queryKeys.memberVisits(sessionGeneration, siteId, memberId),
          }),
          queryClient.invalidateQueries({
            queryKey: queryKeys.memberHistory(sessionGeneration, siteId, memberId, {}),
          }),
          queryClient.invalidateQueries({
            queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
          }),
          includeResults ? visitResultsQuery.refetch() : Promise.resolve(),
        ]);
      }
    },
    [
      memberId,
      activeVisitId,
      activeVisitStatus,
      visitDetailQuery,
      measurementsQuery,
      visitDevicesQuery,
      visitResultsQuery,
      queryClient,
      sessionGeneration,
      siteId,
    ],
  );

  const handleMeasurementMutation = useCallback(
    async (_res, { refreshDevices = true } = {}) => {
      if (!memberId || !activeVisitId) return;
      await Promise.all([
        visitDetailQuery.refetch(),
        measurementsQuery.refetch(),
        refreshDevices ? visitDevicesQuery.refetch() : Promise.resolve(),
        queryClient.invalidateQueries({
          queryKey: queryKeys.memberVisits(sessionGeneration, siteId, memberId),
        }),
        queryClient.invalidateQueries({
          queryKey: queryKeys.memberHistory(sessionGeneration, siteId, memberId, {}),
        }),
        queryClient.invalidateQueries({
          queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
        }),
      ]);
    },
    [
      memberId,
      activeVisitId,
      visitDetailQuery,
      measurementsQuery,
      visitDevicesQuery,
      queryClient,
      sessionGeneration,
      siteId,
    ],
  );

  const handleDevicesSnapshot = useCallback(
    (snapshot) => {
      if (!snapshot) return;
      queryClient.setQueryData(
        queryKeys.devices(sessionGeneration, siteId, activeVisitId || null),
        snapshot,
      );
    },
    [queryClient, sessionGeneration, siteId, activeVisitId],
  );

  if (!member) {
    return (
      <section className="in-panel narrow">
        <EmptyState
          icon="users"
          title="Cần chọn thành viên gia đình trước"
          description="Chọn đúng người cần theo dõi hoặc tạo hồ sơ mới trước khi chuẩn bị đo."
          actionLabel="Mở danh sách thành viên"
          onAction={onOpenMembers}
        />
      </section>
    );
  }

  async function handleVisitCreatedOrUpdated(res, message) {
    const nextVisit = res?.visit;
    if (!nextVisit?._id) return;
    queryClient.setQueryData(
      queryKeys.visitDetail(sessionGeneration, siteId, member.id, nextVisit._id),
      res,
    );
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: queryKeys.memberVisits(sessionGeneration, siteId, member.id),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.memberHistory(sessionGeneration, siteId, member.id, {}),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
      }),
    ]);
    if (message) {
      onNotify?.(message);
    }
    if (activeVisitId !== nextVisit._id) {
      onOpenVisit?.(nextVisit._id);
    }
  }

  const memberVisits = visitsQuery.data?.visits || [];
  const activeRequests = measurementsQuery.data?.requests || [];
  const visitSummary = activeVisit && activeVisit.status !== 'draft' ? (
    <VisitReadyPanel
      key={`${activeVisit._id}-v${activeVisit.version}-${activeVisit.status}`}
      member={member}
      visit={activeVisit}
      requests={activeRequests}
      api={api}
      onVisitUpdated={handleVisitCreatedOrUpdated}
      onReloadVisit={() => visitDetailQuery.refetch()}
      onCreateNewVisit={() => onClearVisit?.(member.id)}
      onOpenHistory={() => onOpenHistory?.(member.id)}
    />
  ) : null;

  return (
    <div className={`in-tracking-page ${visitResultsQuery.data?.results?.length ? 'has-result' : ''}`}>
      <div className="in-tracking-main">
        {activeVisitId ? (
          visitDetailQuery.isLoading ? (
            <section className="in-panel">
              <div className="panel-head">
                <h2>Đang tải lần theo dõi…</h2>
              </div>
              <div className="in-showcase-pad">
                <Skeleton rows={4} label="Đang tải dữ liệu lần theo dõi…" />
              </div>
            </section>
          ) : visitDetailQuery.error ? (
            <section className="in-panel">
              <div className="in-showcase-pad">
                <ErrorBanner
                  message={visitDetailQuery.error.message}
                  onRetry={() => void visitDetailQuery.refetch()}
                />
                <Button variant="outline" onClick={() => onClearVisit?.(member.id)}>
                  Quay lại chọn chế độ theo dõi
                </Button>
              </div>
            </section>
          ) : activeVisit ? (
            activeVisit.status === 'draft' ? (
              <IntakeEditor
                key={activeVisit._id}
                member={member}
                visit={activeVisit}
                evaluation={evaluation}
                questionnaire={questionnaireQuery.data?.questionnaire || null}
                questionnaireLoading={questionnaireQuery.isLoading}
                questionnaireError={questionnaireQuery.error?.message || ''}
                api={api}
                intents={intents}
                onVisitUpdated={handleVisitCreatedOrUpdated}
                onReloadVisit={() => visitDetailQuery.refetch()}
                onRetryQuestionnaire={() => void questionnaireQuery.refetch()}
              />
            ) : (
              <div className="in-focus-stack">
                {isMeasurementEligible && (
                  <MeasurementFocus
                    key={`measure-${activeVisit._id}`}
                    member={member}
                    visit={activeVisit}
                    requests={activeRequests}
                    results={visitResultsQuery.data?.results || []}
                    devices={visitDevicesQuery.data?.devices || []}
                    controlEnabled={visitDevicesQuery.data?.control_enabled ?? controlEnabled}
                    isDemo={isDemo}
                    isAuthenticated={isAuthenticated}
                    sessionGeneration={sessionGeneration}
                    pollingIntervalMs={pollingIntervalMs}
                    api={api}
                    intents={intents}
                    onDevicesSnapshot={handleDevicesSnapshot}
                    onPollRefresh={handlePollRefresh}
                    onAfterMutation={handleMeasurementMutation}
                    onOpenHistory={() => onOpenHistory?.(member.id)}
                    onCreateNewVisit={() => onClearVisit?.(member.id)}
                    onNotify={onNotify}
                    onJournalSaved={handleVisitCreatedOrUpdated}
                    onReloadVisit={() => visitDetailQuery.refetch()}
                    visitSummaryContent={visitSummary}
                  />
                )}
                {!isMeasurementEligible && visitSummary}
              </div>
            )
          ) : (
            <section className="in-panel">
              <EmptyState
                icon="pulse"
                title="Lần theo dõi không thuộc hồ sơ đang chọn"
                description="Chọn lại một lần theo dõi của thành viên này hoặc tạo lượt mới."
                actionLabel="Tạo lần theo dõi mới"
                onAction={() => onClearVisit?.(member.id)}
              />
            </section>
          )
        ) : (
          <section className="in-panel">
            <div className="panel-head">
              <div>
                <h2>Chọn cách theo dõi</h2>
              </div>
            </div>

            <div className="in-showcase-pad">
              <Field
                label="Thành viên áp dụng"
                renderControl={(props) => (
                  <select
                    {...props}
                    value={member.id}
                    onChange={(e) => onSelectMember?.(e.target.value)}
                  >
                    {members.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.name} ({m.birth})
                      </option>
                    ))}
                  </select>
                )}
              />
            </div>

            <div className="in-mode-picker" role="group" aria-label="Chế độ theo dõi">
              <button
                type="button"
                className={`in-mode-tab ${mode === 'routine' ? 'is-active' : ''}`}
                aria-pressed={mode === 'routine'}
                onClick={() => setMode('routine')}
              >
                <strong>Đo định kỳ</strong>
                <small>Không cần bảng hỏi</small>
              </button>
              <button
                type="button"
                className={`in-mode-tab ${mode === 'intake' ? 'is-active' : ''}`}
                aria-pressed={mode === 'intake'}
                onClick={() => setMode('intake')}
              >
                <strong>Ghi nhận tình trạng</strong>
                <small>Khi có triệu chứng</small>
              </button>
            </div>

            {mode === 'routine' ? (
              <RoutineForm
                key={`routine-${member.id}`}
                member={member}
                api={api}
                intents={intents}
                onCreated={(res) =>
                  handleVisitCreatedOrUpdated(
                    res,
                    'Đã chuẩn bị lần đo định kỳ. Có thể chuyển sang đo chỉ số ở bước tiếp theo.',
                  )
                }
                onRefreshMember={onRefreshMember}
              />
            ) : (
              <IntakeCreateForm
                key={`intake-${member.id}`}
                member={member}
                api={api}
                intents={intents}
                onCreated={(res) =>
                  handleVisitCreatedOrUpdated(
                    res,
                    'Đã tạo bản nháp ghi nhận tình trạng. Mời điền thông tin và bảng hỏi.',
                  )
                }
                onRefreshMember={onRefreshMember}
              />
            )}
          </section>
        )}
      </div>

      <aside className="in-tracking-side">
        <details open={!visitResultsQuery.data?.results?.length}>
          <summary className="in-details-summary">Các lần theo dõi ({memberVisits.length})</summary>
        <RecentTrackingList
          visits={memberVisits}
          activeVisitId={activeVisit?._id || ''}
          isLoading={visitsQuery.isLoading}
          errorMessage={visitsQuery.error?.message || ''}
          onRefresh={() => void visitsQuery.refetch()}
          onSelectVisit={(visitId) => onOpenVisit?.(visitId)}
        />
        </details>
      </aside>
    </div>
  );
}
