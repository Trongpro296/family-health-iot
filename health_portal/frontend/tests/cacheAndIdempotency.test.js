import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '../src/api/errors.js';
import { createIntentStore, runWithIdempotentIntent } from '../src/api/idempotency.js';
import {
  createAppQueryClient,
  queryKeys,
  resetSessionCache,
  shouldRetryGet,
  switchMemberCache,
} from '../src/app/queryClient.js';

describe('Query keys, cache isolation, GET retry bounds, and idempotent intents', () => {
  it('scopes query keys by generation, site, member, visit, result, and normalized filters', () => {
    const k1 = queryKeys.memberHistory(1, 'site_a', 'pat_1', { from: '2026-12-01', page: '2' });
    const k2 = queryKeys.memberHistory(2, 'site_a', 'pat_1', { from: '2026-12-01', page: 2 });
    const k3 = queryKeys.memberHistory(1, 'site_b', 'pat_1', { from: '2026-12-01', page: 2 });
    const k4 = queryKeys.memberHistory(1, 'site_a', 'pat_2', { from: '2026-12-01', page: 2 });

    expect(k1).not.toEqual(k2);
    expect(k1).not.toEqual(k3);
    expect(k1).not.toEqual(k4);
    expect(queryKeys.resultWaveform(1, 'site_a', 'pat_1', 'res_9')).toContain('res_9');
    expect(queryKeys.visitMeasurements(1, 'site_a', 'pat_1', 'vis_3')).toContain('vis_3');
  });

  it('bounds GET retries to transient network/5xx errors and disables automatic mutation retries', () => {
    const qc = createAppQueryClient();
    expect(qc.getDefaultOptions().mutations.retry).toBe(false);

    expect(shouldRetryGet(0, new ApiError({ kind: 'network', status: 0 }))).toBe(true);
    expect(shouldRetryGet(1, new ApiError({ kind: 'server', status: 503 }))).toBe(true);
    expect(shouldRetryGet(2, new ApiError({ kind: 'network', status: 0 }))).toBe(false);
    expect(shouldRetryGet(0, new ApiError({ kind: 'auth', status: 401 }))).toBe(false);
    expect(shouldRetryGet(0, new ApiError({ kind: 'forbidden', status: 403 }))).toBe(false);
    expect(shouldRetryGet(0, new ApiError({ kind: 'conflict', status: 409 }))).toBe(false);
    expect(shouldRetryGet(0, new DOMException('Aborted', 'AbortError'))).toBe(false);
  });

  it('cancels in-flight requests and removes previous member cache on member switch and logout', async () => {
    const qc = createAppQueryClient();
    const keyA = queryKeys.memberHistory(3, 'site_1', 'pat_a', {});
    const keyWaveA = queryKeys.resultWaveform(3, 'site_1', 'pat_a', 'res_1');
    const keyB = queryKeys.memberHistory(3, 'site_1', 'pat_b', {});
    const keyQuest = queryKeys.questionnaire(3, 'site_1');

    qc.setQueryData(keyA, { patient_id: 'pat_a', results: [{ _id: 'res_a' }] });
    qc.setQueryData(keyWaveA, { waveform: [1, 2, 3] });
    qc.setQueryData(keyB, { patient_id: 'pat_b', results: [{ _id: 'res_b' }] });
    qc.setQueryData(keyQuest, { questions: [] });

    await switchMemberCache(qc, {
      generation: 3,
      siteId: 'site_1',
      previousMemberId: 'pat_a',
      nextMemberId: 'pat_b',
    });

    expect(qc.getQueryData(keyA)).toBeUndefined();
    expect(qc.getQueryData(keyWaveA)).toBeUndefined();
    expect(qc.getQueryData(keyB)).toEqual({ patient_id: 'pat_b', results: [{ _id: 'res_b' }] });

    await resetSessionCache(qc);
    expect(qc.getQueryData(keyB)).toBeUndefined();
    expect(qc.getQueryData(keyQuest)).toBeUndefined();
  });

  it('preserves operation_id across response errors AND post-commit reload failures until confirmed', async () => {
    const store = createIntentStore();
    const seenOps = [];
    let attempt = 0;

    // Attempt 1: network timeout on mutation
    await expect(
      runWithIdempotentIntent(store, 'routine:pat_1', {
        mutate: async (opId) => {
          attempt += 1;
          seenOps.push(opId);
          throw new ApiError({ kind: 'network', status: 0, message: 'timeout' });
        },
      }),
    ).rejects.toBeInstanceOf(ApiError);

    // Attempt 2: mutation succeeds on backend, but post-commit reload fails!
    await expect(
      runWithIdempotentIntent(store, 'routine:pat_1', {
        mutate: async (opId) => {
          attempt += 1;
          seenOps.push(opId);
          return { visit: { _id: 'vis_1', version: 2 } };
        },
        reload: async () => {
          throw new ApiError({ kind: 'network', status: 0, message: 'reload failed' });
        },
      }),
    ).rejects.toBeInstanceOf(ApiError);

    expect(store.peek('routine:pat_1')?.state).toBe('committed_reload_pending');

    // Attempt 3: caller retries same intent -> still reuses the SAME operation_id, then both mutate+reload pass
    const reloadSpy = vi.fn(async () => {});
    const finalRes = await runWithIdempotentIntent(store, 'routine:pat_1', {
      mutate: async (opId) => {
        attempt += 1;
        seenOps.push(opId);
        return { visit: { _id: 'vis_1', version: 2 } };
      },
      reload: reloadSpy,
    });

    expect(attempt).toBe(3);
    expect(new Set(seenOps).size).toBe(1);
    expect(reloadSpy).toHaveBeenCalledTimes(1);
    expect(finalRes.visit._id).toBe('vis_1');
    expect(store.peek('routine:pat_1')).toBeNull();

    // Subsequent intentionally new operation receives a brand new operation_id
    const nextOp = store.getOrCreate('routine:pat_1');
    expect(nextOp).not.toBe(seenOps[0]);
  });
});
