import { ensureExpectedVersion } from './errors.js';

export function createFamilyApi(client) {
  return {
    getTelegramStatus(patientId, { signal } = {}) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/telegram`, { method: 'GET', signal });
    },
    createTelegramLink(patientId) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/telegram-link`, { method: 'POST', body: {} });
    },
    unlinkTelegram(patientId, connectionVersion) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/telegram-unlink`, {
        method: 'POST', body: { confirmed_patient_id: patientId, connection_version: connectionVersion },
      });
    },
    testTelegram(patientId, connectionVersion) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/telegram-test`, {
        method: 'POST', body: { confirmed_patient_id: patientId, connection_version: connectionVersion },
      });
    },
    confirmDemoTelegram(patientId) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/telegram-demo-confirm`, { method: 'POST', body: {} });
    },
    getOverview({ signal } = {}) {
      return client.request('/api/family', {
        method: 'GET',
        signal,
      });
    },

    getHistory(patientId, { signal } = {}) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/history`, {
        method: 'GET',
        signal,
      });
    },

    async updatePreferences(patientId, { expectedVersion, reminder }) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      return client.request(`/api/family/${encodeURIComponent(patientId)}/preferences`, {
        method: 'POST',
        body: {
          expected_version: version,
          reminder,
        },
      });
    },

    postReminderAction(patientId, { action }) {
      return client.request(`/api/family/${encodeURIComponent(patientId)}/reminder-action`, {
        method: 'POST',
        body: { action },
      });
    },
  };
}
