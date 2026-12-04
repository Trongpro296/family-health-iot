import { describe, expect, it, vi } from 'vitest';
import {
  ApiError,
  buildOperationId,
  createApiClient,
  createPortalApi,
  resolveConfirmedMeasurementState,
} from '../src/api/index.js';

function makeResponse(body, status = 200) {
  const text = typeof body === 'string' ? body : JSON.stringify(body);
  return {
    ok: status >= 200 && status < 300,
    status,
    text: async () => text,
  };
}

describe('API client, CSRF, session generation, and endpoint contracts', () => {
  it('sends same-origin cookies and X-CSRF-Token on mutations and distinguishes network errors from 401', async () => {
    const calls = [];
    const unauthorizedCalls = [];
    const fetchMock = vi.fn(async (url, init = {}) => {
      calls.push({ url, init });
      if (url === '/api/demo') {
        return makeResponse({ csrf: 'csrf_token_abc', demo: true, context: { site_id: 's1' } });
      }
      if (url === '/api/patients' && init.method === 'POST') {
        return makeResponse({ patient: { _id: 'pat_1', version: 1 } });
      }
      if (url === '/api/family' && init.method === 'GET') {
        throw new TypeError('network down');
      }
      if (url === '/api/session' && init.method === 'GET') {
        return makeResponse({ error: 'expired' }, 401);
      }
      return makeResponse({});
    });

    const client = createApiClient({
      fetchImpl: fetchMock,
      onUnauthorized: (info) => unauthorizedCalls.push(info),
    });
    const api = createPortalApi(client);

    // Pre-login 401 does not invoke onUnauthorized
    await expect(api.session.getSession()).rejects.toMatchObject({
      kind: 'auth',
      status: 401,
      isAuthError: true,
    });
    expect(unauthorizedCalls).toHaveLength(0);

    // Open demo -> client stores CSRF in memory only
    const demoData = await api.session.openDemo();
    client.setSessionAuth({ csrf: demoData.csrf, incrementGeneration: true });
    expect(client.getCsrfToken()).toBe('csrf_token_abc');

    const op = buildOperationId();
    expect(op).toMatch(/^op_[a-f0-9]{32}$/);
    await api.members.createMember({
      displayName: 'Nguyễn Minh An',
      birth: { precision: 'year', value: 1998 },
      consentGranted: true,
      operationId: op,
    });

    const createCall = calls[2];
    expect(createCall.init.credentials).toBe('same-origin');
    expect(createCall.init.headers['X-CSRF-Token']).toBe('csrf_token_abc');
    expect(createCall.init.headers['Content-Type']).toBe('application/json');

    // Network error does NOT clear session/CSRF or fire onUnauthorized
    await expect(api.family.getOverview()).rejects.toMatchObject({
      kind: 'network',
      status: 0,
      isNetworkError: true,
    });
    expect(client.isAuthenticated()).toBe(true);
    expect(client.getCsrfToken()).toBe('csrf_token_abc');
    expect(unauthorizedCalls).toHaveLength(0);

    // Active-session 401 clears session, bumps generation, and triggers onUnauthorized
    const genBefore = client.getSessionGeneration();
    await expect(api.session.getSession()).rejects.toMatchObject({ status: 401, isAuthError: true });
    expect(client.isAuthenticated()).toBe(false);
    expect(client.getCsrfToken()).toBe('');
    expect(client.getSessionGeneration()).toBe(genBefore + 1);
    expect(unauthorizedCalls).toHaveLength(1);
  });

  it('rejects stale responses if sessionGeneration changes mid-flight', async () => {
    let resolveDelayed;
    const fetchMock = vi.fn(
      () =>
        new Promise((resolve) => {
          resolveDelayed = resolve;
        }),
    );
    const client = createApiClient({ fetchImpl: fetchMock });
    client.setSessionAuth({ csrf: 'csrf_1', incrementGeneration: false });
    const api = createPortalApi(client);

    const pending = api.family.getHistory('pat_a');
    // Session switches before delayed GET finishes
    client.setSessionAuth({ csrf: 'csrf_2', incrementGeneration: true });

    resolveDelayed(makeResponse({ patient_id: 'pat_a', visits: [], results: [] }));
    await expect(pending).rejects.toMatchObject({
      kind: 'stale',
      isStaleGeneration: true,
    });
  });

  it('requires integer expected_version/expected_patient_version and covers all portal domain routes', async () => {
    const requests = [];
    const fetchMock = vi.fn(async (url, init = {}) => {
      requests.push({
        url,
        method: init.method || 'GET',
        body: init.body ? JSON.parse(init.body) : undefined,
        headers: init.headers || {},
      });
      return makeResponse({ ok: true });
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    client.setSessionAuth({ csrf: 'csrf_live', incrementGeneration: true });
    const api = createPortalApi(client);

    // expected_version must never be omitted silently
    await expect(api.members.updateMember('pat_1', { displayName: 'New' })).rejects.toBeInstanceOf(ApiError);
    await expect(api.tracking.createVisit({ patientId: 'pat_1', confirmed: true, reason: 'X' })).rejects.toMatchObject({
      code: 'expected_version_required',
    });
    await expect(api.tracking.submitVisit('vis_1', { expectedVersion: 1.5 })).rejects.toMatchObject({
      code: 'expected_version_required',
    });
    await expect(api.family.updatePreferences('pat_1', { reminder: { enabled: true } })).rejects.toMatchObject({
      code: 'expected_version_required',
    });
    await expect(api.privacy.exportHistory('pat_1', { confirmedPatientId: 'pat_2' })).rejects.toMatchObject({
      code: 'patient_confirmation_mismatch',
    });
    await expect(
      api.privacy.approveDeletion('pat_1', { confirmedPatientId: 'pat_1', expectedVersion: null }),
    ).rejects.toMatchObject({ code: 'expected_version_required' });
    expect(requests).toHaveLength(0);

    const op = buildOperationId();
    await api.members.listMembers('Minh');
    await api.members.getMember('pat_1');
    await api.members.updateMember('pat_1', { expectedVersion: 2, displayName: 'Minh B' });
    await api.tracking.listVisits('pat_1');
    await api.tracking.getQuestionnaire('respiratory-intake-draft-v1');
    await api.tracking.createRoutineVisit({
      patientId: 'pat_1',
      expectedPatientVersion: 2,
      confirmed: true,
      answers: { time_of_day: 'morning' },
      operationId: op,
    });
    await api.tracking.getVisit('vis_1');
    await api.tracking.updateVisit('vis_1', { expectedVersion: 1, notes: 'Ổn định' });
    await api.tracking.submitVisit('vis_1', { expectedVersion: 2, operationId: op });
    await api.tracking.saveVisitJournal('vis_1', {
      expectedVersion: 3,
      entry: { time_of_day: 'morning', activity: 'resting', note: 'Tốt' },
    });
    await api.tracking.cancelVisit('vis_1', { expectedVersion: 3 });
    await api.devices.listDevices('vis_1');
    await api.devices.probeDevice('esp32-01');
    await api.measurements.listMeasurements('vis_1');
    await api.measurements.startMeasurement({ assessmentId: 'vis_1', deviceId: 'esp32-01', operationId: op });
    await api.measurements.getMeasurement('req_1');
    await api.measurements.cancelMeasurement('req_1');
    await api.measurements.simulateDemoDevice({ action: 'finish', requestId: 'req_1', mode: 'good' });
    await api.results.listResults('vis_1');
    await api.results.getWaveform('res_1');
    await api.family.updatePreferences('pat_1', {
      expectedVersion: 2,
      reminder: { enabled: true, time: '20:00', weekdays: [0, 2, 4] },
    });
    await api.family.postReminderAction('pat_1', { action: 'snooze' });
    await api.privacy.exportHistory('pat_1', { confirmedPatientId: 'pat_1' });
    await api.privacy.requestDeletion('pat_1', { expectedVersion: 2 });
    await api.privacy.approveDeletion('pat_1', { confirmedPatientId: 'pat_1', expectedVersion: 3 });
    await api.privacy.getDeletionStatus('del_1');

    expect(requests.map((r) => `${r.method} ${r.url}`)).toEqual([
      'GET /api/patients?query=Minh',
      'GET /api/patients/pat_1',
      'PATCH /api/patients/pat_1',
      'GET /api/visits?patient_id=pat_1',
      'GET /api/questionnaire?version=respiratory-intake-draft-v1',
      'POST /api/visits/routine',
      'GET /api/visits/vis_1',
      'PATCH /api/visits/vis_1',
      'POST /api/visits/vis_1/submit',
      'POST /api/visits/vis_1/journal',
      'POST /api/visits/vis_1/cancel',
      'GET /api/devices?assessment_id=vis_1',
      'POST /api/devices/esp32-01/probe',
      'GET /api/measurements?assessment_id=vis_1',
      'POST /api/measurements',
      'GET /api/measurements/req_1',
      'POST /api/measurements/req_1/cancel',
      'POST /api/demo/device/simulate',
      'GET /api/results?assessment_id=vis_1',
      'GET /api/results/res_1/waveform',
      'POST /api/family/pat_1/preferences',
      'POST /api/family/pat_1/reminder-action',
      'POST /api/family/pat_1/export',
      'POST /api/family/pat_1/privacy-request',
      'POST /api/family/pat_1/approve-deletion',
      'GET /api/deletions/del_1',
    ]);
  });

  it('never marks cancel_requested or network interruptions as cancelled or failed before backend confirmation', () => {
    expect(
      resolveConfirmedMeasurementState({ _id: 'req_1', state: 'cancel_requested' }, { networkError: true }),
    ).toEqual({
      state: 'cancel_requested',
      isTerminal: false,
      unconfirmedByNetwork: true,
    });

    expect(
      resolveConfirmedMeasurementState({ _id: 'req_1', state: 'cancelled' }, { networkError: false }),
    ).toEqual({
      state: 'cancelled',
      isTerminal: true,
      unconfirmedByNetwork: false,
    });
  });
});
