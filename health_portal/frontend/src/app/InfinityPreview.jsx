import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { Route, Routes, useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AppShell,
  ROUTE_TITLES,
  buildSectionPath,
  getSectionFromPathname,
} from '../components/layout/index.js';
import {
  Button,
  Dialog,
  Skeleton,
} from '../components/ui/index.js';
import RouteLoadBoundary from '../components/ui/RouteLoadBoundary.jsx';
import ConnectionStatus from '../components/ui/ConnectionStatus.jsx';
import {
  LoginPage,
  ProtectedRoute,
  canApproveDeletion,
} from '../features/auth/index.js';
import {
  API_OVERVIEW_LIMIT,
  formatDateTimeParts,
  normalizeMember,
} from '../features/members/memberUtils.js';
import MemberFormDialog from '../features/members/MemberFormDialog.jsx';
import {
  computeDueReminders,
} from '../features/reminders/reminderUtils.js';
import ReminderBanner from '../features/reminders/ReminderBanner.jsx';
import { useReminderClock } from '../features/reminders/useReminderClock.js';
import { useOptionalSession } from '../hooks/useSession.js';
import { queryKeys } from './queryClient.js';
import {
  extractMemberIdFromPath,
  extractResultIdFromPath,
  extractVisitIdFromPath,
} from './router.jsx';

const HelpPage = lazy(() => import('../features/help/HelpPage.jsx'));
const PrivacyPage = lazy(() => import('../features/privacy/PrivacyPage.jsx'));
const DeviceListPage = lazy(() => import('../features/devices/DeviceListPage.jsx'));
const OverviewPage = lazy(() => import('../features/overview/OverviewPage.jsx'));
const MemberHistoryPage = lazy(() => import('../features/results/MemberHistoryPage.jsx'));
const MembersPage = lazy(() => import('../features/members/MembersPage.jsx'));
const RemindersPage = lazy(() => import('../features/reminders/RemindersPage.jsx'));
const ComponentsShowcase = lazy(() => import('../features/showcase/ComponentsShowcase.jsx'));
const TrackingPage = lazy(() => import('../features/tracking/TrackingPage.jsx'));

function formatMetric(metric, digits = 0) {
  if (!metric || metric.technical_valid === false || metric.value === null || metric.value === undefined) {
    return '—';
  }
  const num = Number(metric.value);
  if (!Number.isFinite(num)) return '—';
  return digits > 0 ? num.toFixed(digits) : String(Math.round(num));
}

function normalizeApiHistoryRow(result) {
  const { date, time } = formatDateTimeParts(result?.computed_at);
  const metrics = result?.metrics || {};
  const pulse = formatMetric(metrics.bpm || metrics.pulse_bpm || metrics.hr || metrics.pulse, 0);
  const oxygen = formatMetric(metrics.spo2 || metrics.spo2_pct, 1);
  const temp = formatMetric(
    metrics.surface_temperature || metrics.temp_object_c || metrics.temperature || metrics.temp || metrics.temp_c,
    2,
  );
  const allMissing = pulse === '—' && oxygen === '—' && temp === '—';
  const partial = pulse === '—' || oxygen === '—' || temp === '—';
  const status = allMissing
    ? 'Chưa có chỉ số hợp lệ'
    : partial
      ? 'Chỉ số từng phần'
      : 'Đủ 3 chỉ số';
  return {
    id: result._id,
    assessmentId: result.assessment_id,
    date,
    time,
    pulse,
    oxygen,
    temp,
    status,
    warning: partial,
  };
}

function AuthenticatedRoutes({
  page,
  connection,
  api,
  intents,
  sessionGeneration,
  siteId,
  isDemo,
  controlEnabled,
  isAuthenticated,
  activeMember,
  activeMemberId,
  activeVisitId,
  activeResultId,
  memberWithLatestMetrics,
  liveMembers,
  overviewQuery,
  membersListQuery,
  historyQuery,
  scopedHistoryData,
  displayedHistory,
  devicesQuery,
  liveDevices,
  primaryDevice,
  deviceId,
  deviceStatus,
  query,
  setQuery,
  dialog,
  setDialog,
  handleSelectMember,
  handleClearSelection,
  handleMemberSaved,
  handleRefreshMember,
  onOpenVisit,
  onClearVisit,
  onOpenResult,
  onClearResult,
  onNotify,
  go,
  setSearchParams,
  searchParams,
  isAdmin,
  dueReminderMembers,
  reminderNowMs,
  onReminderSaved,
  onPrivacyApproved,
  onReminderActionDone,
}) {
  const [createMemberDialogKey, setCreateMemberDialogKey] = useState(0);

  const selectMemberAndSwitch = (nextId, targetSection) => {
    handleSelectMember(nextId, targetSection);
  };

  const clearMemberAndReset = () => {
    handleClearSelection();
  };

  const overviewElement = (
    <OverviewPage
      members={liveMembers}
      activeMember={activeMember}
      activeMemberId={activeMemberId}
      memberWithLatestMetrics={memberWithLatestMetrics}
      overviewLoading={overviewQuery.isLoading}
      overviewError={overviewQuery.error}
      historyLoading={historyQuery.isLoading}
      scopedHistoryData={scopedHistoryData}
      displayedHistory={displayedHistory}
      devices={liveDevices}
      primaryDevice={primaryDevice}
      deviceId={deviceId}
      deviceStatus={deviceStatus}
      memberLimit={API_OVERVIEW_LIMIT}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onStartTrackingForMember={(id) => selectMemberAndSwitch(id, 'tracking')}
      onContinueVisit={(visitId) => onOpenVisit?.(visitId, activeMemberId)}
      onOpenCreateMember={() => {
        intents?.reset('member:create');
        setCreateMemberDialogKey((k) => k + 1);
        setDialog('member');
      }}
      onOpenMembers={() => go('members')}
      onOpenHistory={() => go('history')}
      onOpenDevices={() => go('devices')}
      onOpenReminders={() => go('reminders')}
      onRetryOverview={() => void overviewQuery.refetch()}
    />
  );

  const membersElement = (
    <MembersPage
      members={liveMembers}
      activeMember={activeMember}
      submittedQuery={query}
      isLoading={query ? membersListQuery.isLoading : overviewQuery.isLoading}
      isFetching={query ? membersListQuery.isFetching : overviewQuery.isFetching}
      errorMessage={(query ? membersListQuery.error : overviewQuery.error)?.message || ''}
      api={api}
      intents={intents}
      onSearchSubmit={(nextQuery) => setQuery(nextQuery)}
      onClearSearch={() => setQuery('')}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onClearSelection={clearMemberAndReset}
      onMemberSaved={handleMemberSaved}
      onRefreshMember={handleRefreshMember}
      onStartTracking={(id) => selectMemberAndSwitch(id, 'tracking')}
      onOpenHistory={(id) => selectMemberAndSwitch(id, 'history')}
      onRetryList={() => void (query ? membersListQuery.refetch() : overviewQuery.refetch())}
    />
  );

  const trackingElement = (
    <TrackingPage
      key={activeMemberId || 'no-member'}
      member={activeMember}
      members={liveMembers}
      activeVisitId={activeVisitId}
      api={api}
      intents={intents}
      sessionGeneration={sessionGeneration}
      siteId={siteId}
      isDemo={isDemo}
      controlEnabled={controlEnabled}
      isAuthenticated={isAuthenticated}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onOpenVisit={onOpenVisit}
      onClearVisit={onClearVisit}
      onOpenMembers={() => go('members')}
      onOpenHistory={(id) => selectMemberAndSwitch(id, 'history')}
      onRefreshMember={handleRefreshMember}
      onNotify={onNotify}
    />
  );

  const historyElement = (
    <MemberHistoryPage
      key={activeMemberId || 'history-no-member'}
      member={activeMember}
      members={liveMembers}
      activeResultId={activeResultId}
      searchParams={searchParams}
      setSearchParams={setSearchParams}
      api={api}
      sessionGeneration={sessionGeneration}
      siteId={siteId}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onOpenResult={onOpenResult}
      onClearResult={onClearResult}
      onOpenTrackingVisit={(visitId) => onOpenVisit?.(visitId, activeMemberId)}
      onOpenTracking={() => go('tracking')}
      onOpenMembers={() => go('members')}
      onNotify={onNotify}
    />
  );

  const devicesElement = (
    <DeviceListPage
      devices={liveDevices}
      controlEnabled={devicesQuery?.data?.control_enabled ?? controlEnabled}
      isLoading={Boolean(devicesQuery?.isLoading)}
      error={devicesQuery?.error || null}
      isDemo={isDemo}
      isAuthenticated={isAuthenticated}
      sessionGeneration={sessionGeneration}
      api={api}
      onRefreshDevices={() => devicesQuery?.refetch()}
      onNotify={onNotify}
    />
  );

  const remindersElement = (
    <RemindersPage
      member={activeMember}
      members={liveMembers}
      api={api}
      sessionGeneration={sessionGeneration}
      serverNowMs={reminderNowMs}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onRefreshMember={handleRefreshMember}
      onReminderSaved={onReminderSaved}
      onOpenMembers={() => go('members')}
      onOpenTracking={(id) => selectMemberAndSwitch(id, 'tracking')}
      onNotify={onNotify}
    />
  );

  const privacyElement = (
    <PrivacyPage
      member={activeMember}
      members={liveMembers}
      isAdmin={isAdmin}
      api={api}
      sessionGeneration={sessionGeneration}
      siteId={siteId}
      jobId={searchParams.get('job') || ''}
      onSelectMember={(id) => selectMemberAndSwitch(id)}
      onOpenMembers={() => go('members')}
      onRefreshMember={handleRefreshMember}
      onSaved={onReminderSaved}
      onApproved={(res) => {
        setSearchParams({ job: res.job_id }, { replace: true });
        void onPrivacyApproved?.();
      }}
      onClearJob={() => setSearchParams({}, { replace: true })}
      onNotify={onNotify}
    />
  );

  const dialogTitle =
    dialog === 'session'
      ? 'Phiên làm việc'
      : dialog === 'delete'
        ? 'Yêu cầu xóa dữ liệu'
        : 'Chuẩn bị đo';

  void page;

  return (
    <>
      <ReminderBanner
        dueMembers={dueReminderMembers}
        api={api}
        hidden={page === 'login'}
        onOpenMeasurement={(memberId) => selectMemberAndSwitch(memberId, 'tracking')}
        onActionDone={onReminderActionDone}
        onNotify={onNotify}
      />
      <RouteLoadBoundary key={page}>
      <Suspense fallback={<Skeleton rows={4} label="Đang tải màn hình…" />}>
      <Routes>
        <Route path="/" element={<ProtectedRoute>{overviewElement}</ProtectedRoute>} />
        <Route path="/overview" element={<ProtectedRoute>{overviewElement}</ProtectedRoute>} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/members" element={<ProtectedRoute>{membersElement}</ProtectedRoute>} />
        <Route path="/tracking" element={<ProtectedRoute>{trackingElement}</ProtectedRoute>} />
        <Route path="/members/:memberId/tracking" element={<ProtectedRoute>{trackingElement}</ProtectedRoute>} />
        <Route path="/members/:memberId/tracking/:visitId" element={<ProtectedRoute>{trackingElement}</ProtectedRoute>} />
        <Route path="/history" element={<ProtectedRoute>{historyElement}</ProtectedRoute>} />
        <Route path="/members/:memberId/history" element={<ProtectedRoute>{historyElement}</ProtectedRoute>} />
        <Route path="/members/:memberId/history/:resultId" element={<ProtectedRoute>{historyElement}</ProtectedRoute>} />
        <Route path="/devices" element={<ProtectedRoute>{devicesElement}</ProtectedRoute>} />
        <Route path="/reminders" element={<ProtectedRoute>{remindersElement}</ProtectedRoute>} />
        <Route path="/members/:memberId/reminders" element={<ProtectedRoute>{remindersElement}</ProtectedRoute>} />
        <Route path="/help" element={<HelpPage />} />
        <Route path="/privacy" element={<ProtectedRoute>{privacyElement}</ProtectedRoute>} />
        <Route path="/components" element={<ComponentsShowcase />} />
        <Route path="*" element={<ProtectedRoute>{overviewElement}</ProtectedRoute>} />
      </Routes>
      </Suspense>
      </RouteLoadBoundary>

      <MemberFormDialog
        open={dialog === 'member'}
        member={null}
        formKey={`overview-create-${createMemberDialogKey}`}
        api={api}
        intents={intents}
        onClose={() => setDialog('')}
        onSaved={handleMemberSaved}
      />

      <Dialog
        open={Boolean(dialog && dialog !== 'member')}
        title={dialogTitle}
        onClose={() => setDialog('')}
      >
        {dialog === 'session' ? (
          connection
        ) : (
          <div className="dialog-copy">
            <p>
              {dialog === 'delete'
                ? 'Đây là bản xem trước giao diện. Không có yêu cầu xóa nào được gửi.'
                : 'Cố định ngón tay trước, sau đó bấm GPIO33 khi thiết bị yêu cầu. Luồng đo tập trung sẽ mở ở R10.'}
            </p>
            <Button variant="dark" onClick={() => setDialog('')}>
              Đã hiểu
            </Button>
          </div>
        )}
      </Dialog>
    </>
  );
}

export default function InfinityPreview({ connection }) {
  const sessionCtx = useOptionalSession();
  const queryClient = useQueryClient();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const isAuthenticated = Boolean(sessionCtx?.isAuthenticated);
  const isRestoring = Boolean(sessionCtx?.isRestoring);
  const sessionGeneration = sessionCtx?.sessionGeneration ?? 1;
  const session = sessionCtx?.session || null;
  const siteId = sessionCtx?.siteId || '';
  const api = sessionCtx?.api || null;
  const intents = sessionCtx?.intents || null;
  const selectMember = sessionCtx?.selectMember;
  const clearSelectedMember = sessionCtx?.clearSelectedMember;
  const selectedMemberId = sessionCtx?.selectedMemberId || '';
  const selectionCleared = Boolean(sessionCtx?.selectionCleared);
  const updateServerTime = sessionCtx?.updateServerTime;

  const page = getSectionFromPathname(location.pathname);
  const isAdmin = canApproveDeletion(session);

  const routeMemberId = useMemo(
    () => extractMemberIdFromPath(location.pathname) || searchParams.get('member') || '',
    [location.pathname, searchParams],
  );
  const activeVisitId = useMemo(
    () => extractVisitIdFromPath(location.pathname),
    [location.pathname],
  );
  const activeResultId = useMemo(
    () => extractResultIdFromPath(location.pathname),
    [location.pathname],
  );

  useEffect(() => {
    if (!isAuthenticated || !routeMemberId || !selectMember || selectionCleared) return;
    if (selectedMemberId !== routeMemberId) {
      void selectMember(routeMemberId);
    }
  }, [isAuthenticated, routeMemberId, selectedMemberId, selectionCleared, selectMember]);

  const [searchState, setSearchState] = useState({ generation: 0, value: '' });
  const query = isAuthenticated && searchState.generation === sessionGeneration ? searchState.value : '';
  const setQuery = (next) => setSearchState({ generation: sessionGeneration, value: next });
  const [noticeState, setNoticeState] = useState({ generation: 0, text: '' });
  const notice = isAuthenticated && noticeState.generation === sessionGeneration ? noticeState.text : '';
  useEffect(() => {
    if (!noticeState.text) return;
    const timeout = setTimeout(() => setNoticeState((current) =>
      current === noticeState ? { ...current, text: '' } : current), 6000);
    return () => clearTimeout(timeout);
  }, [noticeState]);
  const setNotice = (text) => setNoticeState({ generation: sessionGeneration, text });
  const [dialogState, setDialogState] = useState({ generation: 0, name: '' });
  const activeDialog = isAuthenticated && dialogState.generation === sessionGeneration ? dialogState.name : '';
  const setDialog = (name) => setDialogState({ generation: sessionGeneration, name });

  const overviewQuery = useQuery({
    queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
    queryFn: ({ signal }) => api.family.getOverview({ signal }),
    enabled: Boolean(isAuthenticated && api),
  });

  useEffect(() => {
    const st = overviewQuery.data?.server_time;
    if (st && updateServerTime) {
      updateServerTime(st);
    }
  }, [overviewQuery.data?.server_time, updateServerTime]);

  const membersListQuery = useQuery({
    queryKey: queryKeys.membersList(sessionGeneration, siteId, query),
    queryFn: ({ signal }) => api.members.listMembers(query, { signal }),
    enabled: Boolean(isAuthenticated && api && page === 'members' && query.trim().length > 0),
  });

  const listedMembers = useMemo(() => {
    if (!isAuthenticated) return [];
    const overviewById = new Map((overviewQuery.data?.members || []).map((m) => [m._id, m]));
    const trimmed = page === 'members' ? query.trim() : '';
    const sourceList = trimmed
      ? membersListQuery.data?.patients || []
      : overviewQuery.data?.members || membersListQuery.data?.patients || [];

    return sourceList.map((row) => {
      const merged = overviewById.get(row._id)
        ? { ...overviewById.get(row._id), ...row }
        : row;
      return normalizeMember(merged);
    });
  }, [isAuthenticated, overviewQuery.data, membersListQuery.data, query, page]);

  // A search result is a view of the list, never authority to change the current person.
  // Explicit deep-link IDs must resolve exactly; no fallback to the first family member.
  const showingDeletionJob = page === 'privacy' && Boolean(searchParams.get('job'));
  const targetMemberId = selectionCleared || showingDeletionJob ? '' : routeMemberId || selectedMemberId;
  const knownMember = targetMemberId
    ? (overviewQuery.data?.members || []).find((m) => m._id === targetMemberId)
      || (membersListQuery.data?.patients || []).find((m) => m._id === targetMemberId)
    : null;
  const scopedMemberQuery = useQuery({
    queryKey: queryKeys.memberDetail(sessionGeneration, siteId, targetMemberId),
    queryFn: ({ signal }) => api.members.getMember(targetMemberId, { signal }),
    enabled: Boolean(isAuthenticated && api && targetMemberId && overviewQuery.isSuccess && !knownMember),
  });
  const activeMember = useMemo(() => {
    if (!isAuthenticated || selectionCleared || showingDeletionJob) return null;
    if (targetMemberId) {
      const exact = knownMember || scopedMemberQuery.data?.patient;
      return exact?._id === targetMemberId ? normalizeMember(exact) : null;
    }
    const first = overviewQuery.data?.members?.[0];
    return first ? normalizeMember(first) : null;
  }, [isAuthenticated, selectionCleared, showingDeletionJob, targetMemberId, knownMember, scopedMemberQuery.data, overviewQuery.data]);

  const liveMembers = useMemo(() => {
    if (page !== 'members' && activeMember && !listedMembers.some((m) => m.id === activeMember.id)) {
      return [activeMember, ...listedMembers];
    }
    return listedMembers;
  }, [page, activeMember, listedMembers]);
  const activeMemberId = activeMember?.id || '';

  const historyQuery = useQuery({
    queryKey: queryKeys.memberHistory(sessionGeneration, siteId, activeMemberId, {}),
    queryFn: ({ signal }) => api.family.getHistory(activeMemberId, { signal }),
    enabled: Boolean(isAuthenticated && api && activeMemberId && page === 'overview'),
  });

  useEffect(() => {
    const st = historyQuery.data?.server_time;
    if (st && updateServerTime) {
      updateServerTime(st);
    }
  }, [historyQuery.data?.server_time, updateServerTime]);

  const devicesQuery = useQuery({
    queryKey: queryKeys.devices(sessionGeneration, siteId, null),
    queryFn: ({ signal }) => api.devices.listDevices(null, { signal }),
    enabled: Boolean(isAuthenticated && api && ['devices', 'overview', 'tracking'].includes(page)),
  });

  const scopedHistoryData =
    isAuthenticated && historyQuery.data?.patient_id === activeMemberId ? historyQuery.data : null;

  const displayedHistory = useMemo(() => {
    if (!isAuthenticated || !activeMemberId) return [];
    const rows = scopedHistoryData?.results || [];
    return rows.map(normalizeApiHistoryRow);
  }, [isAuthenticated, activeMemberId, scopedHistoryData]);

  const memberWithLatestMetrics = useMemo(() => {
    if (!activeMember) {
      return {
        id: '',
        name: overviewQuery.isLoading ? 'Đang tải hồ sơ…' : 'Chưa chọn thành viên',
        birth: '—',
        initials: '—',
        pulse: '—',
        oxygen: '—',
        temp: '—',
        date: 'Chưa có lần đo',
        time: '—',
        reminder: null,
      };
    }
    if (displayedHistory.length === 0) return activeMember;
    const latest = displayedHistory[0];
    return {
      ...activeMember,
      pulse: latest.pulse,
      oxygen: latest.oxygen,
      temp: latest.temp,
      date: latest.date,
      time: latest.time,
    };
  }, [activeMember, displayedHistory, overviewQuery.isLoading]);

  const go = (nextSection, memberOverrideId) => {
    setNotice('');
    if (!isAuthenticated && nextSection !== 'help' && nextSection !== 'components' && nextSection !== 'login') {
      const target = buildSectionPath(nextSection);
      navigate(target, { state: { from: target } });
      return;
    }
    const targetMemberId = memberOverrideId !== undefined ? memberOverrideId : activeMemberId;
    navigate(buildSectionPath(nextSection, targetMemberId));
  };

  const handleSelectMember = (nextId, targetSection) => {
    const switched = Boolean(nextId && nextId !== activeMemberId);
    if (selectMember) {
      void selectMember(nextId);
    }
    if (switched && searchParams.toString() && !targetSection) {
      if (page === 'history') {
        navigate(buildSectionPath('history', nextId), { replace: true });
        return;
      }
    }
    if (targetSection) {
      navigate(buildSectionPath(targetSection, nextId));
    } else if (
      page === 'tracking' ||
      page === 'history' ||
      page === 'reminders' ||
      page === 'privacy'
    ) {
      navigate(buildSectionPath(page, nextId), { replace: true });
    }
  };

  const handleClearSelection = () => {
    if (clearSelectedMember) {
      void clearSelectedMember();
    }
    if (page === 'tracking' || page === 'history' || page === 'reminders') {
      navigate(buildSectionPath(page, ''), { replace: true });
    } else if (page === 'privacy') {
      navigate('/privacy', { replace: true });
    }
  };

  const syncPatientCaches = async (savedPatient) => {
    if (!savedPatient?._id) return;
    queryClient.setQueryData(
      queryKeys.memberDetail(sessionGeneration, siteId, savedPatient._id),
      { patient: savedPatient },
    );
    queryClient.setQueryData(
      queryKeys.familyOverview(sessionGeneration, siteId),
      (prev) => {
        if (!prev?.members) return prev;
        return {
          ...prev,
          members: prev.members.map((m) =>
            m._id === savedPatient._id ? { ...m, ...savedPatient } : m,
          ),
        };
      },
    );
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
      }),
      queryClient.invalidateQueries({
        queryKey: [...queryKeys.scope(sessionGeneration, siteId), 'members'],
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.memberScope(sessionGeneration, siteId, savedPatient._id),
      }),
    ]);
  };

  const handleMemberSaved = async (savedPatient, { mode } = {}) => {
    if (!savedPatient?._id) return;
    if (mode === 'create') {
      setQuery('');
    }
    await syncPatientCaches(savedPatient);
    if (selectMember) {
      await selectMember(savedPatient._id);
    }
    setNotice('Hồ sơ thành viên đã được lưu.');
  };

  const handleReminderSaved = async (savedPatient, { targetGen } = {}) => {
    if (targetGen !== undefined && targetGen !== sessionGeneration) return;
    await syncPatientCaches(savedPatient);
  };

  const handleReminderActionDone = async (savedPatient) => {
    await syncPatientCaches(savedPatient);
  };

  const handleRefreshMember = async (memberId) => {
    if (!api || !memberId) return null;
    const res = await api.members.getMember(memberId);
    queryClient.setQueryData(
      queryKeys.memberDetail(sessionGeneration, siteId, memberId),
      res,
    );
    await queryClient.invalidateQueries({
      queryKey: queryKeys.familyOverview(sessionGeneration, siteId),
    });
    return normalizeMember(res.patient);
  };



  const liveDevices = devicesQuery.data?.devices || [];
  const primaryDevice = liveDevices[0] || null;
  const deviceId = primaryDevice?._id || primaryDevice?.device_id || 'Chưa có thiết bị';
  const deviceStatus = !primaryDevice
    ? 'Chưa có phản hồi kiểm tra'
    : primaryDevice.ready_for_request === true
      ? 'Sẵn sàng nhận lệnh'
      : primaryDevice.busy
        ? 'Đang bận / đang đối soát'
        : 'Chưa sẵn sàng';

  const apiError = isAuthenticated
    ? overviewQuery.error || scopedMemberQuery.error || membersListQuery.error || historyQuery.error || devicesQuery.error
    : null;
  const statusBanner =
    page !== 'login' ? sessionCtx?.networkNotice || apiError?.message || '' : '';

  const accountSubtitle = isAuthenticated
    ? session?.context?.login || 'Tài khoản'
    : isRestoring
      ? 'Đang kiểm tra phiên…'
      : 'Đăng nhập';

  const demoBannerText =
    isAuthenticated && session?.demo
      ? 'Dữ liệu minh họa · Không điều khiển thiết bị thật'
      : '';

  const showMemberStrip =
    isAuthenticated && ['members', 'tracking', 'history', 'reminders', 'privacy'].includes(page);

  const pageTitle = ROUTE_TITLES[page] || 'Tổng quan';
  const pageDescription =
    page === 'login'
      ? 'Mở hồ sơ gia đình hoặc dùng thử bản minh họa.'
      : page === 'overview'
        ? ''
        : page === 'components'
          ? 'Bộ component dùng chung theo thiết kế INFINITY v3 đã duyệt (R06).'
          : '';

  const handleOpenSessionOrLogin = () => {
    if (isAuthenticated) {
      setDialog('session');
      return;
    }
    if (page === 'login') {
      document.getElementById('login-card')?.scrollIntoView({ block: 'start' });
      return;
    }
    navigate('/login', {
      state: { from: `${location.pathname || '/overview'}${location.search || ''}` },
    });
  };

  const { serverNowMs: reminderNowMs } = useReminderClock({
    enabled: isAuthenticated,
    serverTimeOffsetMs: sessionCtx?.serverTimeOffsetMs ?? 0,
  });

  const dueReminderMembers = useMemo(
    () => (isAuthenticated ? computeDueReminders(liveMembers, reminderNowMs) : []),
    [isAuthenticated, liveMembers, reminderNowMs],
  );

  return (
    <AppShell
      activeSection={page}
      pageTitle={pageTitle}
      pageDescription={pageDescription}
      connectionStatus={isAuthenticated && ['overview', 'devices', 'tracking'].includes(page) ? (
        <ConnectionStatus api={api} generation={sessionGeneration} siteId={siteId} device={primaryDevice}
          onRefreshDevices={() => devicesQuery.refetch()} />
      ) : null}
      headerAction={page === 'login' ? null : undefined}
      accountSubtitle={accountSubtitle}
      demoBannerText={demoBannerText}
      isAuthenticated={isAuthenticated}
      busy={Boolean(sessionCtx?.busy)}
      selectedMember={activeMember ? memberWithLatestMetrics : null}
      showMemberStrip={showMemberStrip}
      onChangeMember={() => go('members')}
      statusBanner={statusBanner}
      onDismissStatusBanner={sessionCtx?.dismissNetworkNotice}
      notice={notice}
      onDismissNotice={() => setNotice('')}
      onNavigate={(sectionKey) => go(sectionKey)}
      onOpenSession={handleOpenSessionOrLogin}
      onOpenLogin={handleOpenSessionOrLogin}
      onLogout={() => {
        if (sessionCtx?.logout) {
          void sessionCtx.logout();
        }
      }}
      onOpenComponents={import.meta.env.DEV ? () => go('components') : undefined}
    >
      {isAuthenticated ? (
        <AuthenticatedRoutes
          key={`auth-${sessionGeneration}`}
          page={page}
          connection={connection}
          api={api}
          intents={intents}
          sessionGeneration={sessionGeneration}
          siteId={siteId}
          isDemo={Boolean(session?.demo)}
          controlEnabled={Boolean(session?.control_enabled)}
          isAuthenticated={isAuthenticated}
          activeMember={activeMember}
          activeMemberId={activeMemberId}
          activeVisitId={activeVisitId}
          activeResultId={activeResultId}
          memberWithLatestMetrics={memberWithLatestMetrics}
          liveMembers={liveMembers}
          overviewQuery={overviewQuery}
          membersListQuery={membersListQuery}
          historyQuery={historyQuery}
          scopedHistoryData={scopedHistoryData}
          displayedHistory={displayedHistory}
          devicesQuery={devicesQuery}
          liveDevices={liveDevices}
          primaryDevice={primaryDevice}
          deviceId={deviceId}
          deviceStatus={deviceStatus}
          query={query}
          setQuery={setQuery}
          dialog={activeDialog}
          setDialog={setDialog}
          handleSelectMember={handleSelectMember}
          handleClearSelection={handleClearSelection}
          handleMemberSaved={handleMemberSaved}
          handleRefreshMember={handleRefreshMember}
          onOpenVisit={(visitId, memberOverrideId) => {
            const targetMember = memberOverrideId || activeMemberId;
            if (!targetMember || !visitId) return;
            navigate(
              `/members/${encodeURIComponent(targetMember)}/tracking/${encodeURIComponent(visitId)}`,
            );
          }}
          onClearVisit={(memberOverrideId) => {
            const targetMember = memberOverrideId || activeMemberId;
            navigate(buildSectionPath('tracking', targetMember));
          }}
          onOpenResult={(resultId, queryString) => {
            if (!activeMemberId || !resultId) return;
            const suffix = queryString ? `?${queryString}` : '';
            navigate(
              `/members/${encodeURIComponent(activeMemberId)}/history/${encodeURIComponent(resultId)}${suffix}`,
            );
          }}
          onClearResult={(queryString) => {
            const suffix = queryString ? `?${queryString}` : '';
            navigate(`${buildSectionPath('history', activeMemberId)}${suffix}`);
          }}
          onNotify={setNotice}
          go={go}
          setSearchParams={setSearchParams}
          searchParams={searchParams}
          isAdmin={isAdmin}
          dueReminderMembers={dueReminderMembers}
          reminderNowMs={reminderNowMs}
          onPrivacyApproved={async () => {
            await clearSelectedMember?.();
            await queryClient.cancelQueries({ queryKey: queryKeys.allScoped() });
            queryClient.removeQueries({ queryKey: [...queryKeys.scope(sessionGeneration, siteId), 'member'] });
            await queryClient.invalidateQueries({ queryKey: queryKeys.allScoped() });
          }}
          onReminderSaved={handleReminderSaved}
          onReminderActionDone={handleReminderActionDone}
        />
      ) : (
        <Routes key={`anon-${sessionGeneration}`}>
          <Route path="/" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/overview" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/members" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/tracking" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/members/:memberId/tracking" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/members/:memberId/tracking/:visitId" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/history" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/members/:memberId/history" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/members/:memberId/history/:resultId" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/devices" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/reminders" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/members/:memberId/reminders" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/help" element={<HelpPage />} />
          <Route path="/privacy" element={<ProtectedRoute>{null}</ProtectedRoute>} />
          <Route path="/components" element={<ComponentsShowcase />} />
          <Route path="*" element={<ProtectedRoute>{null}</ProtectedRoute>} />
        </Routes>
      )}
    </AppShell>
  );
}
