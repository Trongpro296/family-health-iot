export class ApiError extends Error {
  constructor({
    message,
    status = 0,
    code = '',
    kind = 'client',
    details = null,
    cause = null,
  }) {
    super(message || 'Chưa thể hoàn thành thao tác.', cause ? { cause } : undefined);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.kind = kind;
    this.details = details;
  }

  get isNetworkError() {
    return this.kind === 'network';
  }

  get isAuthError() {
    return this.kind === 'auth';
  }

  get isForbidden() {
    return this.kind === 'forbidden';
  }

  get isConflict() {
    return this.kind === 'conflict';
  }

  get isStaleGeneration() {
    return this.kind === 'stale';
  }

  get isRetryableGet() {
    if (this.kind === 'network') return true;
    return this.status === 429 || this.status >= 500;
  }
}

export function isAbortError(err) {
  return Boolean(err && (err.name === 'AbortError' || err.kind === 'abort'));
}

export function ensureExpectedVersion(value, fieldName = 'expected_version') {
  if (!Number.isInteger(value) || value < 1) {
    throw new ApiError({
      kind: 'client',
      status: 0,
      code: 'expected_version_required',
      message: `Thiếu ${fieldName} hợp lệ (số nguyên >= 1). Vui lòng tải lại dữ liệu trước khi lưu.`,
    });
  }
  return value;
}

export function buildOperationId() {
  if (typeof globalThis.crypto?.randomUUID === 'function') {
    return `op_${globalThis.crypto.randomUUID().replace(/-/g, '')}`;
  }
  if (typeof globalThis.crypto?.getRandomValues === 'function') {
    const bytes = new Uint8Array(16);
    globalThis.crypto.getRandomValues(bytes);
    const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
    return `op_${hex}`;
  }
  const part = () => Math.floor(Math.random() * 0xffffffff).toString(16).padStart(8, '0');
  return `op_${part()}${part()}${part()}${part()}`;
}

export function ensureOperationId(operationId) {
  const value = operationId || buildOperationId();
  if (typeof value !== 'string' || !/^op_[a-zA-Z0-9_-]{8,64}$/.test(value)) {
    throw new ApiError({
      kind: 'client',
      status: 0,
      code: 'invalid_operation_id',
      message: 'Mã thao tác (operation_id) chưa hợp lệ.',
    });
  }
  return value;
}

export function classifyHttpStatus(status) {
  if (status === 401) return 'auth';
  if (status === 403) return 'forbidden';
  if (status === 409) return 'conflict';
  if (status === 404) return 'not_found';
  if (status === 400 || status === 422) return 'validation';
  if (status >= 500) return 'server';
  return 'client';
}
