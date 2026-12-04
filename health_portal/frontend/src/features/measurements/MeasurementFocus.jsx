import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ApiError,
  TERMINAL_MEASUREMENT_STATES,
  runWithIdempotentIntent,
} from '../../api/index.js';
import {
  Badge,
  Button,
  DetailsPanel,
  EmptyState,
  ErrorBanner,
  Field,
  Icon,
} from '../../components/ui/index.js';
import ResultDetail from '../results/ResultDetail.jsx';
import MeasurementCoach from './MeasurementCoach.jsx';
import MeasurementProgress from './MeasurementProgress.jsx';
import {
  DEVICE_REASON_LABELS,
  ERROR_REASON_LABELS,
  REQUEST_STATE_LABELS,
  canCancelMeasurementRequest,
  canCreateMeasurementForVisit,
  formatReadinessSummary,
  formatTimestampVn,
  getActiveMeasurementRequest,
  getLatestCurrentResult,
  hasAnyPendingProbe,
  isPendingProbe,
} from './measurementUtils.js';
import {
  MEASUREMENT_POLL_INTERVAL_MS,
  useMeasurementPolling,
  waitForFreshDeviceProbe,
} from './useMeasurementPolling.js';

export default function MeasurementFocus({
  member,
  visit,
  requests = [],
  results = [],
  devices = [],
  controlEnabled = false,
  isDemo = false,
  isAuthenticated = true,
  sessionGeneration = 1,
  pollingIntervalMs = MEASUREMENT_POLL_INTERVAL_MS,
  api,
  intents,
  onDevicesSnapshot,
  onPollRefresh,
  onAfterMutation,
  onOpenHistory,
  onCreateNewVisit,
  onNotify,
  onJournalSaved,
  onReloadVisit,
  visitSummaryContent = null,
}) {
  const [selectedDeviceId, setSelectedDeviceId] = useState('');
  const [focusMode, setFocusMode] = useState(true);
  const [probing, setProbing] = useState(false);
  const [starting, setStarting] = useState(false);
  const [cancelling, setCancelling] = useState(false);
  const [simBusy, setSimBusy] = useState(false);
  const [error, setError] = useState('');

  const startLockRef = useRef(false);
  const committedRequestRef = useRef(null);
  const mountedRef = useRef(true);
  const probeAbortRef = useRef(null);
  const contextRef = useRef({
    memberId: member?.id || '',
    visitId: visit?._id || '',
    sessionGeneration,
  });

  useEffect(() => {
    contextRef.current = {
      memberId: member?.id || '',
      visitId: visit?._id || '',
      sessionGeneration,
    };
  }, [member?.id, visit?._id, sessionGeneration]);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      probeAbortRef.current?.abort();
    };
  }, []);

  const currentDevice =
    devices.find((d) => (d._id || d.device_id) === selectedDeviceId) || devices[0] || null;
  const currentDeviceId = currentDevice?._id || currentDevice?.device_id || '';
  const activeReq = getActiveMeasurementRequest(requests);
  const latestReq = requests[0] || null;
  const latestRes = getLatestCurrentResult(results);
  const pendingProbe = hasAnyPendingProbe(devices);
  const canCreate = canCreateMeasurementForVisit(visit, requests, results);
  const isRemeasure = requests.length > 0 && canCreate;
  const readiness = formatReadinessSummary(currentDevice);

  useEffect(() => {
    const committed = requests.find((request) => request._id === committedRequestRef.current);
    if (committed && TERMINAL_MEASUREMENT_STATES.has(committed.state)) committedRequestRef.current = null;
  }, [requests]);

  const startIntentKey = `measurement:start:${visit?._id}:${currentDeviceId}:${requests.length}`;

  const handlePoll = useCallback(async () => {
    if (!onPollRefresh) return;
    await onPollRefresh({ includeDevices: true, includeResults: true });
  }, [onPollRefresh]);

  useMeasurementPolling({
    enabled: Boolean(visit && visit.status !== 'draft'),
    isAuthenticated,
    sessionGeneration,
    visitId: visit?._id || '',
    hasActiveRequest: Boolean(activeReq),
    hasPendingProbe: pendingProbe,
    intervalMs: pollingIntervalMs,
    onPoll: handlePoll,
  });

  async function handleManualProbe() {
    if (!api || !currentDeviceId || probing || starting) return;
    setError('');
    setProbing(true);
    try {
      await api.devices.probeDevice(currentDeviceId);
      await onPollRefresh?.({ includeDevices: true });
      onNotify?.('Đã gửi yêu cầu kiểm tra thiết bị. Chờ phản hồi…');
    } catch (err) {
      setError(err?.message || 'Chưa gửi được yêu cầu kiểm tra thiết bị.');
    } finally {
      if (mountedRef.current) setProbing(false);
    }
  }

  async function handleStartMeasurement() {
    if (!api || !visit?._id || !currentDeviceId) return;
    if (committedRequestRef.current) {
      void onPollRefresh?.({ includeDevices: true, includeResults: true });
      return;
    }
    if (activeReq || !canCreate) return;
    if (startLockRef.current || starting || probing || cancelling) return;
    if (!controlEnabled) {
      setError('Điều khiển đo từ xa đang tắt trên máy chủ.');
      return;
    }

    startLockRef.current = true;
    setError('');
    setStarting(true);

    const originContext = { ...contextRef.current };
    const isSameContext = () =>
      mountedRef.current &&
      contextRef.current.memberId === originContext.memberId &&
      contextRef.current.visitId === originContext.visitId &&
      contextRef.current.sessionGeneration === originContext.sessionGeneration;

    probeAbortRef.current?.abort();
    const abortCtrl = new AbortController();
    probeAbortRef.current = abortCtrl;

    try {
      if (isDemo) {
        const freshDevicesRes = await api.devices.listDevices(visit._id, {
          signal: abortCtrl.signal,
        });
        onDevicesSnapshot?.(freshDevicesRes);
        const freshDev = (freshDevicesRes?.devices || []).find(
          (d) => (d._id || d.device_id) === currentDeviceId,
        );
        if (!freshDev || !freshDev.ready_for_request || freshDev.busy) {
          const reasonList = (freshDev?.readiness_reasons || [])
            .map((r) => DEVICE_REASON_LABELS[r] || r)
            .filter(Boolean);
          throw new Error(
            freshDev?.busy
              ? 'Thiết bị đang bận phục vụ một lượt đo khác.'
              : reasonList.length > 0
                ? `${reasonList.join(' · ')}. Trong phiên minh họa, hãy bấm "1. Phản hồi thiết bị sẵn sàng" trước.`
                : 'Trong phiên minh họa, hãy bấm "1. Phản hồi thiết bị sẵn sàng" trước khi bắt đầu đo.',
          );
        }
      } else {
        onNotify?.('Đang kiểm tra trạng thái ESP32 trước khi phát lệnh đo…');
        await waitForFreshDeviceProbe({
          api,
          deviceId: currentDeviceId,
          visitId: visit._id,
          isSameContext,
          pollIntervalMs: Math.min(pollingIntervalMs, 600),
          signal: abortCtrl.signal,
          onDevicesSnapshot,
        });
      }

      if (!isSameContext()) return;

      await runWithIdempotentIntent(intents, startIntentKey, {
        mutate: async (operationId) => {
          const response = await api.measurements.startMeasurement({
            assessmentId: visit._id,
            deviceId: currentDeviceId,
            operationId,
          });
          if (isSameContext()) committedRequestRef.current = response?.request?._id || 'awaiting-confirmation';
          return response;
        },
        reload: async (res) => {
          await onAfterMutation?.(res, { refreshDevices: true });
        },
      });
    } catch (err) {
      if (err?.name === 'AbortError' || (err instanceof ApiError && err.isStaleGeneration)) {
        return;
      }
      setError(committedRequestRef.current ? 'Yêu cầu đã được lưu. Bấm Làm mới để xem tiến trình.' : err?.message || 'Chưa tạo được yêu cầu đo trên thiết bị.');
    } finally {
      startLockRef.current = false;
      if (mountedRef.current) setStarting(false);
    }
  }

  async function handleCancelMeasurement() {
    if (!api || !activeReq || !canCancelMeasurementRequest(activeReq) || cancelling) return;
    setError('');
    setCancelling(true);
    try {
      const res = await api.measurements.cancelMeasurement(activeReq._id);
      await onAfterMutation?.(res, { refreshDevices: true });
      onNotify?.('Đã gửi lệnh hủy yêu cầu đo. Đang chờ ESP32 xác nhận.');
    } catch (err) {
      setError(err?.message || 'Chưa gửi được yêu cầu hủy.');
    } finally {
      if (mountedRef.current) setCancelling(false);
    }
  }

  async function handleDemoSim(action) {
    if (!api || !isDemo || simBusy) return;
    setError('');
    setSimBusy(true);
    try {
      const targetReq = activeReq || latestReq;
      await api.measurements.simulateDemoDevice({
        action,
        requestId: targetReq?._id || undefined,
      });
      await onPollRefresh?.({ includeDevices: true, includeResults: true });
    } catch (err) {
      setError(err?.message || 'Chưa chạy được mô phỏng thiết bị.');
    } finally {
      if (mountedRef.current) setSimBusy(false);
    }
  }

  function renderDeviceReadinessBlock() {
    return (
      <div className="in-device-coord">
        <div className="in-device-coord-head">
          <h3>Trạng thái thiết bị ESP32</h3>
          <Button
            variant="text"
            onClick={() => void onPollRefresh?.({ includeDevices: true, includeResults: true })}
            disabled={starting || probing}
          >
            Làm mới
          </Button>
        </div>

        {!controlEnabled && (
          <div className="in-notice" role="status">
            <span>
              <strong>Điều khiển đo đang tắt.</strong> Liên hệ người quản lý thiết bị.
            </span>
          </div>
        )}

        {devices.length === 0 ? (
          <EmptyState
            icon="device"
            title="Chưa đăng ký thiết bị đo"
            description="Quản trị viên cần gắn thiết bị HOME_ASSESSMENT cho không gian gia đình trước khi bắt đầu đo."
          />
        ) : (
          <>
            <div className="in-device-select-row">
              <Field
                label="Thiết bị đo áp dụng"
                renderControl={(props) => (
                  <select
                    {...props}
                    value={currentDeviceId}
                    onChange={(e) => {
                      setSelectedDeviceId(e.target.value);
                      intents?.reset(startIntentKey);
                    }}
                    disabled={starting || Boolean(activeReq)}
                  >
                    {devices.map((d) => {
                      const id = d._id || d.device_id;
                      return (
                        <option key={id} value={id}>
                          {id} ({d.mode || '—'})
                        </option>
                      );
                    })}
                  </select>
                )}
              />
              <Button
                variant="outline"
                onClick={() => void handleManualProbe()}
                loading={probing}
                loadingLabel="Đang kiểm tra…"
                disabled={!currentDeviceId || starting}
              >
                Kiểm tra kết nối
              </Button>
            </div>

            {currentDevice && (
              <>
              <Badge tone={readiness.tone}>{readiness.label}</Badge>
              {readiness.reasonsText && <p className="fine-print">{readiness.reasonsText}</p>}
              <DetailsPanel summary="Thông tin kết nối thiết bị">
              <dl className="in-review-meta">
                <dt>Mức sẵn sàng</dt>
                <dd>
                  <Badge tone={readiness.tone}>{readiness.label}</Badge>
                  {readiness.stale && (
                    <span className="in-stale-tag"> · Dữ liệu quan sát quá hạn (&gt;15s)</span>
                  )}
                </dd>
                <dt>Chế độ &amp; giao thức</dt>
                <dd>
                  <code>{currentDevice.mode || '—'}</code> · v{currentDevice.protocol_version ?? '—'}
                </dd>
                <dt>Đồng hồ &amp; khóa</dt>
                <dd>
                  {currentDevice.clock_synced ? 'Đã đồng bộ giờ chuẩn' : 'Chưa đồng bộ giờ'} · Khóa:{' '}
                  <code>{currentDevice.lease_state || 'idle'}</code>
                  {currentDevice.busy ? ' · Đang bận' : ''}
                </dd>
                <dt>Quan sát gần nhất</dt>
                <dd>
                  {currentDevice.observed_at
                    ? `${formatTimestampVn(currentDevice.observed_at)} (${currentDevice.age_seconds ?? 0}s trước)`
                    : 'Chưa từng nhận phản hồi kiểm tra'}
                </dd>
                {readiness.reasonsText && (
                  <>
                    <dt>Lý do chi tiết</dt>
                    <dd>{readiness.reasonsText}</dd>
                  </>
                )}
              </dl>
              </DetailsPanel>
              </>
            )}

            {currentDevice && isPendingProbe(currentDevice) && (
              <p className="fine-print" role="status">
                Đang chờ phản hồi kiểm tra thiết bị…
              </p>
            )}
          </>
        )}
      </div>
    );
  }

  function renderAttemptHistory() {
    if (requests.length === 0) return null;
    return (
      <div className="in-attempt-list">
        <h4>Lịch sử các lần đo ({requests.length})</h4>
        {requests.map((r, idx) => {
          const stLabel = REQUEST_STATE_LABELS[r.state] || r.state;
          const rsn =
            (r.device_reason && r.device_reason !== 'none'
              ? ERROR_REASON_LABELS[r.device_reason] || r.device_reason
              : '') ||
            (r.outcome ? ERROR_REASON_LABELS[r.outcome] || r.outcome : '');
          return (
            <div key={r._id} className="in-attempt-row">
              <div>
                <strong>
                  Lần #{requests.length - idx} · {stLabel}
                </strong>
                <small>
                  {formatTimestampVn(r.created_at)}
                </small>
              </div>
              <Badge tone={TERMINAL_MEASUREMENT_STATES.has(r.state) ? 'neutral' : 'info'}>
                {rsn || stLabel}
              </Badge>
            </div>
          );
        })}
      </div>
    );
  }

  function renderDemoSimulator() {
    if (!isDemo) return null;
    return (
      <section className="in-panel in-demo-sim" aria-label="Mô phỏng ESP32 trong bản minh họa">
        <div className="panel-head">
          <div>
            <span className="in-strip-eyebrow">Chỉ có ở bản minh họa RAM</span>
            <h3>Mô phỏng phản hồi ESP32</h3>
          </div>
          <Badge tone="neutral">{currentDeviceId || 'TEST-HOME-DEMO'}</Badge>
        </div>
        <div className="in-showcase-pad">
          <p className="fine-print">
            Gửi sự kiện qua pipeline thật MeasurementService → MeasurementStatus → MeasurementResults trong phiên RAM.
          </p>
          <div className="in-showcase-row">
            <Button
              variant="outline"
              onClick={() => void handleDemoSim('probe_ready')}
              disabled={simBusy}
            >
              1. Phản hồi thiết bị sẵn sàng
            </Button>
            <Button
              variant="outline"
              onClick={() => void handleDemoSim('hold_busy')}
              disabled={simBusy}
            >
              Giả lập thiết bị bận
            </Button>
            <Button
              variant="outline"
              onClick={() => void handleDemoSim('release_busy')}
              disabled={simBusy}
            >
              Giải phóng bận
            </Button>
            {activeReq && (
              <>
                <Button
                  variant="outline"
                  onClick={() => void handleDemoSim('step_next')}
                  disabled={simBusy}
                >
                  Tiến 1 pha trạng thái
                </Button>
                <Button
                  variant="dark"
                  onClick={() => void handleDemoSim('complete_good')}
                  disabled={simBusy}
                >
                  Hoàn tất đo tín hiệu tốt
                </Button>
                <Button
                  variant="outline"
                  onClick={() => void handleDemoSim('complete_partial')}
                  disabled={simBusy}
                >
                  Thiếu SpO₂ (partial)
                </Button>
                <Button
                  variant="outline"
                  onClick={() => void handleDemoSim('complete_poor')}
                  disabled={simBusy}
                >
                  Tín hiệu kém (đo lại)
                </Button>
                <Button
                  variant="danger"
                  onClick={() => void handleDemoSim('cancel_on_device')}
                  disabled={simBusy}
                >
                  Xác nhận hủy từ ESP32
                </Button>
              </>
            )}
          </div>
        </div>
      </section>
    );
  }

  // Focused active measurement layout (Requirement 3 & 4):
  // Puts Coach, Progress, and Cancel FIRST; collapses device parameters & request/attempt details.
  if (activeReq && focusMode) {
    return (
      <div className="in-focus-stack">
        <div className="in-focus-bar">
          <span className="fine-print">
            Màn hình đo tập trung · <strong>{member?.name}</strong>
          </span>
          <Button variant="text" onClick={() => setFocusMode(false)}>
            Xem toàn bộ lần theo dõi
          </Button>
        </div>

        <MeasurementCoach member={member} request={activeReq} />

        <section className="in-panel">
          <div className="in-showcase-pad">
            {error && <ErrorBanner message={error} onRetry={() => void handlePoll()} />}
            <MeasurementProgress request={activeReq} />

            <div className="in-showcase-row in-focus-actions">
              {canCancelMeasurementRequest(activeReq) && (
                <Button
                  variant="danger"
                  onClick={() => void handleCancelMeasurement()}
                  loading={cancelling}
                  loadingLabel="Đang gửi lệnh hủy…"
                >
                  Hủy yêu cầu đo
                </Button>
              )}
              <Button
                variant="outline"
                onClick={() => void onPollRefresh?.({ includeDevices: true, includeResults: true })}
                disabled={cancelling}
              >
                Cập nhật trạng thái ngay
              </Button>
            </div>
          </div>

          <div className="in-showcase-pad">
            <DetailsPanel summary={`Thiết bị & lịch sử đo (${requests.length})`}>
              <div className="in-focus-details-inner">
                {renderDeviceReadinessBlock()}
                <dl className="in-review-meta">
                  <dt>Thiết bị áp dụng</dt>
                  <dd>
                    <code>{activeReq.device_id}</code>
                  </dd>
                  <dt>Yêu cầu hủy</dt>
                  <dd>
                    {activeReq.cancel_requested
                      ? 'Đã gửi lệnh hủy — đang chờ ESP32 xác nhận'
                      : 'Chưa có yêu cầu hủy'}
                  </dd>
                </dl>
                {renderAttemptHistory()}
                {visitSummaryContent}
              </div>
            </DetailsPanel>
          </div>
        </section>

        {renderDemoSimulator()}
      </div>
    );
  }

  const hasCompletedLatestResult = Boolean(
    !activeReq &&
      latestReq &&
      TERMINAL_MEASUREMENT_STATES.has(latestReq.state) &&
      latestRes?.request_id === latestReq._id,
  );

  return (
    <div className="in-focus-stack">
      {activeReq && (
        <div className="in-focus-bar">
          <span className="fine-print">Đang hiển thị đầy đủ thông số kỹ thuật</span>
          <Button variant="outline" onClick={() => setFocusMode(true)}>
            <Icon name="pulse" size={15} /> Mở màn hình đo tập trung
          </Button>
        </div>
      )}

      {hasCompletedLatestResult && (
        <ResultDetail
          member={member}
          visit={visit}
          result={latestRes}
          requests={requests}
          api={api}
          hasActiveRequest={Boolean(activeReq)}
          canStartRemeasure={Boolean(controlEnabled && currentDeviceId && !starting && !probing)}
          onStartRemeasure={() => void handleStartMeasurement()}
          onNewVisit={onCreateNewVisit}
          onOpenHistory={onOpenHistory}
          onJournalSaved={onJournalSaved}
          onReloadVisit={onReloadVisit}
          attemptHistoryContent={renderAttemptHistory()}
        />
      )}

      {latestReq && !hasCompletedLatestResult && (
        <MeasurementCoach member={member} request={activeReq || latestReq} />
      )}

      <section className="in-panel" aria-label="Điều phối đo trên ESP32">
        <div className="panel-head">
          <div>
            <span className="in-strip-eyebrow">Điều phối thiết bị ESP32</span>
            <h2>
              {activeReq
                ? 'Yêu cầu đo đang xử lý'
                : canCreate
                  ? 'Chuẩn bị & bắt đầu đo'
                  : 'Trạng thái đo của lần theo dõi'}
            </h2>
          </div>
          {latestReq && (
            <Badge tone={TERMINAL_MEASUREMENT_STATES.has(latestReq.state) ? 'neutral' : 'info'}>
              {REQUEST_STATE_LABELS[latestReq.state] || latestReq.state}
            </Badge>
          )}
        </div>

        <div className="in-showcase-pad">
          {error && <ErrorBanner message={error} />}

          {hasCompletedLatestResult ? (
            <DetailsPanel summary={`Điều phối thiết bị ESP32 & chi tiết tiến trình (${requests.length})`}>
              <div className="in-focus-details-inner">
                {renderDeviceReadinessBlock()}
                {latestReq && <MeasurementProgress request={latestReq} />}
                {visitSummaryContent}
              </div>
            </DetailsPanel>
          ) : (
            <>
              {renderDeviceReadinessBlock()}
              {latestReq && <MeasurementProgress request={latestReq} />}

              <div className="in-showcase-row">
                {canCreate && (
                  <Button
                    variant="dark"
                    onClick={() => void handleStartMeasurement()}
                    loading={starting}
                    loadingLabel={isDemo ? 'Đang tạo yêu cầu đo…' : 'Đang kiểm tra ESP32…'}
                    disabled={!controlEnabled || !currentDeviceId || probing || cancelling}
                  >
                    {isRemeasure ? 'Đo lại (phiên đo mới)' : 'Bắt đầu yêu cầu đo trên ESP32'}{' '}
                    <Icon name="arrow" size={16} />
                  </Button>
                )}

                {activeReq && canCancelMeasurementRequest(activeReq) && (
                  <Button
                    variant="danger"
                    onClick={() => void handleCancelMeasurement()}
                    loading={cancelling}
                    loadingLabel="Đang gửi lệnh hủy…"
                  >
                    Hủy yêu cầu đo
                  </Button>
                )}

                {onOpenHistory && (
                  <Button variant="outline" onClick={onOpenHistory}>
                    Xem kết quả &amp; lịch sử
                  </Button>
                )}

                {!activeReq && onCreateNewVisit && (
                  <Button variant="text" onClick={onCreateNewVisit}>
                    Tạo lượt theo dõi khác
                  </Button>
                )}
              </div>

              {(requests.length > 0 || visitSummaryContent) && (
                <DetailsPanel summary={`Chi tiết phiên đo & lịch sử thử (${requests.length})`}>
                  <div className="in-focus-details-inner">
                    {renderAttemptHistory()}
                    {visitSummaryContent}
                  </div>
                </DetailsPanel>
              )}
            </>
          )}
        </div>
      </section>

      {renderDemoSimulator()}
    </div>
  );
}
