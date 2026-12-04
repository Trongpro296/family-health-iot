import { useEffect, useRef } from 'react';
import { ApiError } from '../../api/index.js';
import { DEVICE_REASON_LABELS } from './measurementUtils.js';

export const MEASUREMENT_POLL_INTERVAL_MS = 3000;

/**
 * Polls visit/device/measurement status at ~3s ONLY while authenticated and
 * when an active measurement request or pending device probe is open.
 * Stops cleanly on terminal state, logout/session switch, or unmount.
 */
export function useMeasurementPolling({
  enabled,
  isAuthenticated,
  sessionGeneration,
  visitId,
  hasActiveRequest,
  hasPendingProbe,
  intervalMs = MEASUREMENT_POLL_INTERVAL_MS,
  onPoll,
}) {
  const onPollRef = useRef(onPoll);

  useEffect(() => {
    onPollRef.current = onPoll;
  }, [onPoll]);

  const shouldPoll = Boolean(
    enabled &&
      isAuthenticated &&
      visitId &&
      (hasActiveRequest || hasPendingProbe),
  );

  useEffect(() => {
    if (!shouldPoll) return undefined;

    let cancelled = false;
    let inFlight = false;

    const timer = globalThis.setInterval(() => {
      if (cancelled || inFlight) return;
      inFlight = true;
      Promise.resolve(onPollRef.current?.())
        .catch(() => {
          // Transient polling errors keep active state intact; error banner reflects query state
        })
        .finally(() => {
          inFlight = false;
        });
    }, intervalMs);

    return () => {
      cancelled = true;
      globalThis.clearInterval(timer);
    };
  }, [shouldPoll, sessionGeneration, visitId, intervalMs]);

  return { isPolling: shouldPoll };
}

function sleepWithAbort(ms, signal) {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new DOMException('Thao tác đã hủy.', 'AbortError'));
      return;
    }
    const timer = globalThis.setTimeout(() => {
      if (signal && onAbort) {
        signal.removeEventListener('abort', onAbort);
      }
      resolve();
    }, ms);
    const onAbort = () => {
      globalThis.clearTimeout(timer);
      reject(new DOMException('Thao tác đã hủy.', 'AbortError'));
    };
    if (signal) {
      signal.addEventListener('abort', onAbort, { once: true });
    }
  });
}

/**
 * Probes ESP32 before START and waits specifically for the matching command_id
 * returned by POST /api/devices/:id/probe to transition to `responded`.
 * An earlier / stale responded query is NEVER sufficient to start a new measurement.
 */
export async function waitForFreshDeviceProbe({
  api,
  deviceId,
  visitId,
  isSameContext,
  pollIntervalMs = 600,
  timeoutMs = 22000,
  signal,
  onDevicesSnapshot,
}) {
  if (!api || !deviceId) {
    throw new Error('Chưa chọn thiết bị đo hợp lệ.');
  }
  const sent = await api.devices.probeDevice(deviceId);
  const expectedCommandId = sent?.query?.command_id;
  if (!expectedCommandId) {
    throw new Error('Máy chủ chưa cấp mã lệnh kiểm tra thiết bị (command_id).');
  }

  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (signal?.aborted || (isSameContext && !isSameContext())) {
      throw new ApiError({
        kind: 'stale',
        code: 'context_changed',
        message: 'Hồ sơ, lượt theo dõi hoặc phiên làm việc đã đổi. Chưa tạo yêu cầu đo.',
      });
    }

    const res = await api.devices.listDevices(visitId, { signal });
    if (signal?.aborted || (isSameContext && !isSameContext())) {
      throw new ApiError({
        kind: 'stale',
        code: 'context_changed',
        message: 'Thông tin đã thay đổi trong lúc kiểm tra thiết bị. Chưa tạo yêu cầu đo.',
      });
    }

    onDevicesSnapshot?.(res);
    const devices = res?.devices || [];
    const target = devices.find((d) => (d._id || d.device_id) === deviceId);
    const pendingQuery = target?.pending_query;

    if (pendingQuery && pendingQuery.command_id === expectedCommandId) {
      if (pendingQuery.state === 'responded') {
        if (target.ready_for_request && !target.busy) {
          return { device: target, devicesRes: res, commandId: expectedCommandId };
        }
        const reasonLabels = (target.readiness_reasons || [])
          .map((r) => DEVICE_REASON_LABELS[r] || r)
          .filter(Boolean);
        throw new Error(
          reasonLabels.join(' · ') ||
            (target.busy
              ? 'Thiết bị đang bận phục vụ một lượt đo khác.'
              : 'Thiết bị chưa ở trạng thái sẵn sàng.'),
        );
      }
      if (['failed', 'expired', 'cancelled'].includes(pendingQuery.state)) {
        throw new Error('Lệnh kiểm tra thiết bị đã hết hạn hoặc thất bại. Hãy thử kiểm tra lại.');
      }
    }

    await sleepWithAbort(pollIntervalMs, signal);
  }

  throw new Error(
    'ESP32 chưa phản hồi lệnh kiểm tra mới. Kiểm tra nguồn/Wi-Fi rồi thử lại; chưa tạo yêu cầu đo.',
  );
}
