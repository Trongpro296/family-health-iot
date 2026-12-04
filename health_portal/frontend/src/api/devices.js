export function createDevicesApi(client) {
  return {
    getConnection({ signal } = {}) {
      return client.request('/api/connection', { method: 'GET', signal });
    },
    listDevices(assessmentId = null, { signal } = {}) {
      return client.request('/api/devices', {
        method: 'GET',
        query: assessmentId ? { assessment_id: assessmentId } : undefined,
        signal,
      });
    },

    probeDevice(deviceId) {
      return client.request(`/api/devices/${encodeURIComponent(deviceId)}/probe`, {
        method: 'POST',
        body: {},
      });
    },
  };
}
