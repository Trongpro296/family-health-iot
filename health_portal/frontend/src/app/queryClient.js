import { QueryClient } from '@tanstack/react-query';
import { ApiError, isAbortError } from '../api/errors.js';

// Cache verified raw briefly in memory; no reconnect polling or disk persistence.
export const WAVEFORM_CACHE_OPTIONS = {
  staleTime: 60_000,
  gcTime: 120_000,
  refetchOnReconnect: false,
};

export function normalizeHistoryFilters(filters = {}) {
  const from = typeof filters?.from === 'string' ? filters.from.trim() : '';
  const to = typeof filters?.to === 'string' ? filters.to.trim() : '';
  const pageNum = Number(filters?.page);
  const page = Number.isInteger(pageNum) && pageNum > 0 ? pageNum : 1;
  return { from, to, page };
}

export const queryKeys = {
  bootstrap: () => ['bootstrap'],
  session: (generation) => ['session', generation],
  allScoped: () => ['scope'],
  scope: (generation, siteId) => ['scope', generation, siteId || 'no-site'],
  familyOverview: (generation, siteId) => [
    ...queryKeys.scope(generation, siteId),
    'family',
    'overview',
  ],
  membersList: (generation, siteId, search = '') => [
    ...queryKeys.scope(generation, siteId),
    'members',
    'list',
    { query: typeof search === 'string' ? search.trim() : '' },
  ],
  questionnaire: (generation, siteId, version = 'respiratory-intake-draft-v1') => [
    ...queryKeys.scope(generation, siteId),
    'questionnaire',
    version,
  ],
  devices: (generation, siteId, visitId = null) => [
    ...queryKeys.scope(generation, siteId),
    'devices',
    visitId || null,
  ],
  deletionStatus: (generation, siteId, jobId) => [
    ...queryKeys.scope(generation, siteId),
    'deletion',
    jobId,
  ],
  memberScope: (generation, siteId, memberId) => [
    ...queryKeys.scope(generation, siteId),
    'member',
    memberId,
  ],
  memberDetail: (generation, siteId, memberId) => [
    ...queryKeys.memberScope(generation, siteId, memberId),
    'detail',
  ],
  memberVisits: (generation, siteId, memberId) => [
    ...queryKeys.memberScope(generation, siteId, memberId),
    'visits',
  ],
  memberHistory: (generation, siteId, memberId, filters = {}) => [
    ...queryKeys.memberScope(generation, siteId, memberId),
    'history',
    normalizeHistoryFilters(filters),
  ],
  visitScope: (generation, siteId, memberId, visitId) => [
    ...queryKeys.memberScope(generation, siteId, memberId),
    'visit',
    visitId,
  ],
  visitDetail: (generation, siteId, memberId, visitId) => [
    ...queryKeys.visitScope(generation, siteId, memberId, visitId),
    'detail',
  ],
  visitMeasurements: (generation, siteId, memberId, visitId) => [
    ...queryKeys.visitScope(generation, siteId, memberId, visitId),
    'measurements',
  ],
  measurementDetail: (generation, siteId, memberId, visitId, requestId) => [
    ...queryKeys.visitScope(generation, siteId, memberId, visitId),
    'measurement',
    requestId,
  ],
  visitResults: (generation, siteId, memberId, visitId) => [
    ...queryKeys.visitScope(generation, siteId, memberId, visitId),
    'results',
  ],
  resultWaveform: (generation, siteId, memberId, resultId) => [
    ...queryKeys.memberScope(generation, siteId, memberId),
    'result',
    resultId,
    'waveform',
  ],
};

export function shouldRetryGet(failureCount, error) {
  if (failureCount >= 2) return false;
  if (isAbortError(error)) return false;
  if (error instanceof ApiError) {
    if (error.isStaleGeneration) return false;
    return error.isRetryableGet;
  }
  return false;
}

export function createAppQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: shouldRetryGet,
        retryDelay: (attempt) => Math.min(250 * 2 ** attempt, 1000),
        refetchOnWindowFocus: false,
        refetchOnReconnect: false,
        staleTime: 15_000,
      },
      mutations: {
        retry: false,
      },
    },
  });
}

export async function resetSessionCache(queryClient) {
  await queryClient.cancelQueries({ queryKey: queryKeys.allScoped() });
  queryClient.removeQueries({ queryKey: queryKeys.allScoped() });
}

export async function switchMemberCache(
  queryClient,
  { generation, siteId, previousMemberId, nextMemberId },
) {
  if (!previousMemberId || previousMemberId === nextMemberId) {
    return;
  }
  const prevKey = queryKeys.memberScope(generation, siteId, previousMemberId);
  await queryClient.cancelQueries({ queryKey: prevKey });
  queryClient.removeQueries({ queryKey: prevKey });
  await queryClient.cancelQueries({
    queryKey: [...queryKeys.scope(generation, siteId), 'devices'],
  });
  await queryClient.cancelQueries({
    queryKey: [...queryKeys.scope(generation, siteId), 'questionnaire'],
  });
}
