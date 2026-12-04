export function createResultsApi(client) {
  return {
    listResults(assessmentId, { signal } = {}) {
      return client.request('/api/results', {
        method: 'GET',
        query: { assessment_id: assessmentId },
        signal,
      });
    },

    getWaveform(resultId, { signal } = {}) {
      return client.request(`/api/results/${encodeURIComponent(resultId)}/waveform`, {
        method: 'GET',
        signal,
      });
    },
  };
}
