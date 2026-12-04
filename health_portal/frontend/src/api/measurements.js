import { ensureOperationId } from './errors.js';

export const TERMINAL_MEASUREMENT_STATES = new Set([
  'completed',
  'failed',
  'cancelled',
  'rejected',
  'expired',
]);

/**
 * Prevents optimistic UI transition of `cancel_requested` or transient network
 * interruptions into `cancelled` or `failed` until the backend confirms a
 * terminal state.
 */
export function resolveConfirmedMeasurementState(backendRequest, { networkError = false } = {}) {
  const state = backendRequest?.state || 'pending';
  if (TERMINAL_MEASUREMENT_STATES.has(state)) {
    return {
      state,
      isTerminal: true,
      unconfirmedByNetwork: false,
    };
  }
  return {
    state,
    isTerminal: false,
    unconfirmedByNetwork: Boolean(networkError),
  };
}

export function createMeasurementsApi(client) {
  return {
    listMeasurements(assessmentId, { signal } = {}) {
      return client.request('/api/measurements', {
        method: 'GET',
        query: { assessment_id: assessmentId },
        signal,
      });
    },

    async startMeasurement({ assessmentId, deviceId, operationId }) {
      const op = ensureOperationId(operationId);
      return client.request('/api/measurements', {
        method: 'POST',
        body: {
          assessment_id: assessmentId,
          device_id: deviceId,
          operation_id: op,
        },
      });
    },

    getMeasurement(requestId, { signal } = {}) {
      return client.request(`/api/measurements/${encodeURIComponent(requestId)}`, {
        method: 'GET',
        signal,
      });
    },

    cancelMeasurement(requestId) {
      return client.request(`/api/measurements/${encodeURIComponent(requestId)}/cancel`, {
        method: 'POST',
        body: {},
      });
    },

    simulateDemoDevice({ action, requestId, mode = 'good' }) {
      const body = { action, mode };
      if (requestId) body.request_id = requestId;
      return client.request('/api/demo/device/simulate', {
        method: 'POST',
        body,
      });
    },
  };
}
