import { ApiError, ensureExpectedVersion } from './errors.js';

export function createPrivacyApi(client) {
  return {
    async exportHistory(patientId, { confirmedPatientId } = {}) {
      if (!confirmedPatientId || confirmedPatientId !== patientId) {
        throw new ApiError({
          kind: 'client',
          status: 0,
          code: 'patient_confirmation_mismatch',
          message: 'Vui lòng xác nhận đúng mã hồ sơ thành viên trước khi xuất lịch sử.',
        });
      }
      return client.request(`/api/family/${encodeURIComponent(patientId)}/export`, {
        method: 'POST',
        body: { confirmed_patient_id: confirmedPatientId },
      });
    },

    async requestDeletion(patientId, { expectedVersion } = {}) {
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      return client.request(`/api/family/${encodeURIComponent(patientId)}/privacy-request`, {
        method: 'POST',
        body: { expected_version: version },
      });
    },

    async approveDeletion(patientId, { confirmedPatientId, expectedVersion } = {}) {
      if (!confirmedPatientId || confirmedPatientId !== patientId) {
        throw new ApiError({
          kind: 'client',
          status: 0,
          code: 'patient_confirmation_mismatch',
          message: 'Mã xác nhận thành viên không khớp với hồ sơ đang phê duyệt xóa.',
        });
      }
      const version = ensureExpectedVersion(expectedVersion, 'expected_version');
      return client.request(`/api/family/${encodeURIComponent(patientId)}/approve-deletion`, {
        method: 'POST',
        body: {
          confirmed_patient_id: confirmedPatientId,
          expected_version: version,
        },
      });
    },

    getDeletionStatus(jobId, { signal } = {}) {
      return client.request(`/api/deletions/${encodeURIComponent(jobId)}`, {
        method: 'GET',
        signal,
      });
    },
  };
}
