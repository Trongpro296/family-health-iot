import { useState } from 'react';
import { Badge, Button, DetailsPanel, EmptyState, ErrorBanner, Skeleton } from '../../components/ui/index.js';
import {
  formatReadinessSummary,
  formatTimestampVn,
  hasAnyPendingProbe,
  isPendingProbe,
  useMeasurementPolling,
} from '../measurements/index.js';

export default function DeviceListPage({
  devices = [],
  controlEnabled = false,
  isLoading = false,
  error = null,
  isDemo = false,
  isAuthenticated = true,
  sessionGeneration = 1,
  pollingIntervalMs = 3000,
  api,
  onRefreshDevices,
  onNotify,
}) {
  const [probingDeviceId, setProbingDeviceId] = useState('');
  const [simBusy, setSimBusy] = useState(false);
  const [actionError, setActionError] = useState('');

  const pendingProbe = hasAnyPendingProbe(devices);

  // Poll /api/devices (~3s) strictly when an explicit probe is in flight and while authenticated
  useMeasurementPolling({
    enabled: Boolean(api && pendingProbe),
    isAuthenticated,
    sessionGeneration,
    visitId: 'devices-list',
    hasActiveRequest: false,
    hasPendingProbe: pendingProbe,
    intervalMs: pollingIntervalMs,
    onPoll: onRefreshDevices,
  });

  async function handleProbe(deviceId) {
    if (!api || !deviceId || probingDeviceId) return;
    setActionError('');
    setProbingDeviceId(deviceId);
    try {
      const res = await api.devices.probeDevice(deviceId);
      await onRefreshDevices?.();
      const suffix = res?.query?.command_id ? ` (…${String(res.query.command_id).slice(-8)})` : '';
      onNotify?.(`Đã gửi yêu cầu kiểm tra thiết bị ${deviceId}${suffix}. Chờ ESP32 phản hồi…`);
    } catch (err) {
      setActionError(err?.message || 'Chưa gửi được yêu cầu kiểm tra thiết bị.');
    } finally {
      setProbingDeviceId('');
    }
  }

  async function handleDemoSim(action) {
    if (!api || !isDemo || simBusy) return;
    setActionError('');
    setSimBusy(true);
    try {
      await api.measurements.simulateDemoDevice({ action });
      await onRefreshDevices?.();
    } catch (err) {
      setActionError(err?.message || 'Chưa chạy được mô phỏng thiết bị.');
    } finally {
      setSimBusy(false);
    }
  }

  return (
    <div className="in-focus-stack">
      <section className="in-panel" aria-label="Trạng thái thiết bị gia đình">
        <div className="panel-head">
          <div>
            <h2>Thiết bị gia đình ({devices.length})</h2>
          </div>
          <Button variant="outline" onClick={() => void onRefreshDevices?.()} disabled={isLoading}>
            Làm mới
          </Button>
        </div>

        <div className="in-showcase-pad">
          {!controlEnabled && (
            <div className="in-notice" role="status">
              <span>
                <strong>Điều khiển đo đang tắt.</strong> Liên hệ người quản lý thiết bị để bật khi sẵn sàng.
              </span>
            </div>
          )}

          {(error || actionError) && (
            <ErrorBanner
              message={actionError || error?.message}
              onRetry={() => void onRefreshDevices?.()}
            />
          )}

          {isLoading ? (
            <Skeleton rows={3} label="Đang tải danh sách thiết bị từ máy chủ…" />
          ) : devices.length === 0 ? (
            <EmptyState
              icon="device"
              title="Chưa có thiết bị nào được đăng ký"
              description="Liên hệ người quản lý để thêm thiết bị đo."
            />
          ) : (
            <div className="in-device-list-grid">
              {devices.map((dev) => {
                const devId = dev._id || dev.device_id;
                const readiness = formatReadinessSummary(dev);
                const waitingProbe = isPendingProbe(dev);

                return (
                  <article key={devId} className="in-device-card">
                    <div className="in-device-card-head">
                      <div>
                        <span className="in-strip-eyebrow">Thiết bị ESP32</span>
                        <h3 className="in-wrap-anywhere">{dev.display_name || devId}</h3>
                      </div>
                      <Badge tone={readiness.tone}>{readiness.label}</Badge>
                    </div>

                    <p className="fine-print">{readiness.reasonsText || 'Sẵn sàng bắt đầu lượt đo.'}</p>
                    <DetailsPanel summary="Thông tin thiết bị">
                    <dl className="in-review-meta">
                      <dt>Chế độ &amp; giao thức</dt>
                      <dd>
                        <code>{dev.mode || '—'}</code> · v{dev.protocol_version ?? '—'}
                      </dd>
                      <dt>Đồng hồ chuẩn</dt>
                      <dd>{dev.clock_synced ? 'Đã đồng bộ' : 'Chưa xác nhận'}</dd>
                      <dt>Quan sát gần nhất</dt>
                      <dd>
                        {dev.observed_at
                          ? `${formatTimestampVn(dev.observed_at)} (${dev.age_seconds ?? 0}s trước)`
                          : 'Chưa có phản hồi kiểm tra'}
                        {readiness.stale && (
                          <span className="in-stale-tag"> · Cần kiểm tra lại</span>
                        )}
                      </dd>
                      <dt>Khóa &amp; tình trạng</dt>
                      <dd>
                        <code>{dev.lease_state || 'idle'}</code>
                        {dev.busy ? ' · Đang phục vụ một lượt đo khác' : ' · Không bận'}
                      </dd>
                      {readiness.reasonsText && (
                        <>
                          <dt>Chi tiết sẵn sàng</dt>
                          <dd>{readiness.reasonsText}</dd>
                        </>
                      )}
                    </dl>
                    </DetailsPanel>

                    {waitingProbe && (
                      <p className="fine-print" role="status">
                        Đang chờ phản hồi kiểm tra thiết bị…
                      </p>
                    )}

                    <div className="in-showcase-row">
                      <Button
                        variant="outline"
                        onClick={() => void handleProbe(devId)}
                        loading={probingDeviceId === devId}
                        loadingLabel="Đang kiểm tra…"
                      >
                        Kiểm tra kết nối
                      </Button>

                      {isDemo && (
                        <>
                          <Button
                            variant="outline"
                            onClick={() => void handleDemoSim('probe_ready')}
                            disabled={simBusy}
                          >
                            Mô phỏng sẵn sàng
                          </Button>
                          <Button
                            variant="text"
                            onClick={() => void handleDemoSim(dev.busy ? 'release_busy' : 'hold_busy')}
                            disabled={simBusy}
                          >
                            {dev.busy ? 'Giải phóng thiết bị bận' : 'Giả lập đang bận'}
                          </Button>
                        </>
                      )}
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </section>

      <DetailsPanel summary="Cấu hình phần cứng">
      <div className="device-specs">
        {[
          ['Bộ điều khiển', 'ESP32 · Wi-Fi / MQTT TLS'],
          ['Tín hiệu quang học', 'MAX30102 · RED/IR 100 Hz'],
          ['Nhiệt độ bề mặt', 'MLX90614 · tách khỏi thân nhiệt'],
          ['Kiểm soát sẵn sàng', 'Chỉ xác nhận qua Query/Status thực tế'],
        ].map(([k, v]) => (
          <div key={k}>
            <span>{k}</span>
            <strong>{v}</strong>
          </div>
        ))}
      </div>
      </DetailsPanel>
    </div>
  );
}
