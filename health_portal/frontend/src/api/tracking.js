import { ensureExpectedVersion, ensureOperationId } from './errors.js';

export function createTrackingApi(client) {
  return {
    listVisits(patientId, { signal } = {}) {
      return client.request('/api/visits', {
        method: 'GET',
        query: { patient_id: patientId },
        signal,
      });
    },

    getVisit(visitId, { signal } = {}) {
      return client.request(`/api/visits/${encodeURIComponent(visitId)}`, {
        method: 'GET',
        signal,
      });
    },

    getQuestionnaire(version = 'respiratory-intake-draft-v1', { signal } = {}) {
      return client.request('/api/questionnaire', {
        method: 'GET',
        query: { version },
        signal,
      });
    },

    async createVisit({
      patientId,
      expectedPatientVersion,
      confirmed,
      reason,
      onset,
      notes,
      answers,
      questionnaireVersion,
      operationId,
    }) {
      const version = ensureExpectedVersion(expectedPatientVersion, 'expected_patient_version');
      const op = ensureOperationId(operationId);
      const body = {
        patient_id: patientId,
        expected_patient_version: version,
        confirmed: Boolean(confirmed),
        reason,
        operation_id: op,
      };
      if (onset !== undefined) body.onset = onset;
      if (notes !== undefined) body.notes = notes;
      if (answers !== undefined) body.answers = answers;
      if (questionnaireVersion !== undefined) body.questionnaire_version = questionnaireVersion;
      return client.request('/api/visits', {
        method: 'POST',
        body,
      });
    },

    async createRoutineVisit({
      patientId,
      expectedPatientVersion,
      confirmed,
      reason = 'Đo định kỳ',
      answers = {},
      notes = '',
      operationId,
    }) {
      const version = ensureExpectedVersion(expectedPatientVersion, 'expected_patient_version');
      const op = ensureOperationId(operationId);
      return client.request('/api/visits/routine', {
        method: 'POST',
        body: {
          patient_id: patientId,
          expected_patient_version: version,
          confirmed: Boolean(confirmed),
          reason,
          answers,
          notes,
          operation_id: op,
        },
      });
    },

    async updateVisit(visitId, { expectedVersion, operationId, reason, onset, notes, answers }) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      const body = { expected_version: version };
      if (operationId !== undefined && operationId !== null) {
        body.operation_id = ensureOperationId(operationId);
      }
      if (reason !== undefined) body.reason = reason;
      if (onset !== undefined) body.onset = onset;
      if (notes !== undefined) body.notes = notes;
      if (answers !== undefined) body.answers = answers;
      return client.request(`/api/visits/${encodeURIComponent(visitId)}`, {
        method: 'PATCH',
        body,
      });
    },

    async submitVisit(visitId, { expectedVersion, operationId } = {}) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      const body = { expected_version: version };
      if (operationId !== undefined && operationId !== null) {
        body.operation_id = ensureOperationId(operationId);
      }
      return client.request(`/api/visits/${encodeURIComponent(visitId)}/submit`, {
        method: 'POST',
        body,
      });
    },

    async cancelVisit(visitId, { expectedVersion } = {}) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      return client.request(`/api/visits/${encodeURIComponent(visitId)}/cancel`, {
        method: 'POST',
        body: { expected_version: version },
      });
    },

    async saveVisitJournal(visitId, { expectedVersion, entry }) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      return client.request(`/api/visits/${encodeURIComponent(visitId)}/journal`, {
        method: 'POST',
        body: {
          expected_version: version,
          entry,
        },
      });
    },
  };
}
