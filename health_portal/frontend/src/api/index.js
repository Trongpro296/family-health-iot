import { apiClient, createApiClient } from './client.js';
import { createDevicesApi } from './devices.js';
import {
  ApiError,
  buildOperationId,
  ensureExpectedVersion,
  ensureOperationId,
  isAbortError,
} from './errors.js';
import { createFamilyApi } from './family.js';
import { createIntentStore, runWithIdempotentIntent } from './idempotency.js';
import {
  createMeasurementsApi,
  resolveConfirmedMeasurementState,
  TERMINAL_MEASUREMENT_STATES,
} from './measurements.js';
import { createMembersApi } from './members.js';
import { createPrivacyApi } from './privacy.js';
import { createResultsApi } from './results.js';
import { createSessionApi } from './session.js';
import { createTrackingApi } from './tracking.js';

export function createPortalApi(client = apiClient) {
  return {
    client,
    session: createSessionApi(client),
    members: createMembersApi(client),
    tracking: createTrackingApi(client),
    devices: createDevicesApi(client),
    measurements: createMeasurementsApi(client),
    results: createResultsApi(client),
    family: createFamilyApi(client),
    privacy: createPrivacyApi(client),
  };
}

export const portalApi = createPortalApi(apiClient);

export {
  ApiError,
  TERMINAL_MEASUREMENT_STATES,
  apiClient,
  buildOperationId,
  createApiClient,
  createIntentStore,
  ensureExpectedVersion,
  ensureOperationId,
  isAbortError,
  resolveConfirmedMeasurementState,
  runWithIdempotentIntent,
};
