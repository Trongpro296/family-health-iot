import { buildOperationId, ensureOperationId } from './errors.js';

/**
 * Keeps operation_id stable in RAM across network/response failures AND
 * post-commit reload failures so retries converge idempotently instead of
 * creating duplicate visits, patients, or measurement requests.
 */
export function createIntentStore() {
  const intents = new Map();

  function getOrCreate(intentKey) {
    if (!intentKey) {
      return buildOperationId();
    }
    const existing = intents.get(intentKey);
    if (existing) {
      return existing.operationId;
    }
    const operationId = ensureOperationId(buildOperationId());
    intents.set(intentKey, {
      operationId,
      state: 'pending',
      createdAt: Date.now(),
    });
    return operationId;
  }

  function markReloadPending(intentKey) {
    if (!intentKey) return;
    const existing = intents.get(intentKey);
    if (existing) {
      existing.state = 'committed_reload_pending';
    }
  }

  function complete(intentKey) {
    if (!intentKey) return;
    intents.delete(intentKey);
  }

  function reset(intentKey) {
    if (!intentKey) return null;
    intents.delete(intentKey);
    return getOrCreate(intentKey);
  }

  function peek(intentKey) {
    return intents.get(intentKey) || null;
  }

  function clearAll() {
    intents.clear();
  }

  return {
    getOrCreate,
    markReloadPending,
    complete,
    reset,
    peek,
    clearAll,
  };
}

/**
 * Runs a two-phase idempotent mutation + post-commit verification/reload:
 * If either `mutate(operationId)` or `reload(result, operationId)` fails with
 * a transient/uncertain error, the same operationId stays pinned to `intentKey`.
 * Conflict/validation/auth errors (when indicated by caller or default rules)
 * leave retry decision explicit. Only when both phases succeed is `intentKey` cleared.
 */
export async function runWithIdempotentIntent(intentStore, intentKey, { mutate, reload }) {
  const operationId = intentStore.getOrCreate(intentKey);
  const result = await mutate(operationId);
  if (typeof reload === 'function') {
    intentStore.markReloadPending(intentKey);
    await reload(result, operationId);
  }
  intentStore.complete(intentKey);
  return result;
}
