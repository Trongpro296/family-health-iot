import { ensureExpectedVersion, ensureOperationId } from './errors.js';

export function createMembersApi(client) {
  return {
    listMembers(query = '', { signal } = {}) {
      const trimmed = typeof query === 'string' ? query.trim() : '';
      return client.request('/api/patients', {
        method: 'GET',
        query: trimmed ? { query: trimmed } : undefined,
        signal,
      });
    },

    getMember(patientId, { signal } = {}) {
      return client.request(`/api/patients/${encodeURIComponent(patientId)}`, {
        method: 'GET',
        signal,
      });
    },

    async createMember({ displayName, birth = null, consentGranted, operationId }) {
      const op = ensureOperationId(operationId);
      return client.request('/api/patients', {
        method: 'POST',
        body: {
          display_name: displayName,
          birth,
          consent_granted: Boolean(consentGranted),
          operation_id: op,
        },
      });
    },

    async updateMember(patientId, { expectedVersion, displayName, birth, consentGranted }) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      const body = { expected_version: version };
      if (displayName !== undefined) body.display_name = displayName;
      if (birth !== undefined) body.birth = birth;
      if (consentGranted !== undefined) body.consent_granted = consentGranted;
      return client.request(`/api/patients/${encodeURIComponent(patientId)}`, {
        method: 'PATCH',
        body,
      });
    },
  };
}
