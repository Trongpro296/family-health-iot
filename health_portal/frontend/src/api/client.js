import { ApiError, classifyHttpStatus, isAbortError } from './errors.js';

function buildApiUrl(path, query) {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  const url = cleanPath.startsWith('/api/') || cleanPath === '/api' ? cleanPath : `/api${cleanPath}`;
  if (!query || typeof query !== 'object') {
    return url;
  }
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value === undefined || value === null || value === '') continue;
    params.set(key, String(value));
  }
  const qs = params.toString();
  return qs ? `${url}?${qs}` : url;
}

async function safeParseJson(response) {
  try {
    const raw = await response.text();
    if (!raw) return {};
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function createApiClient({ fetchImpl, onUnauthorized } = {}) {
  let sessionGeneration = 1;
  let csrfToken = '';
  let authenticated = false;
  let unauthorizedHandler = typeof onUnauthorized === 'function' ? onUnauthorized : null;

  function resolveFetch() {
    if (typeof fetchImpl === 'function') return fetchImpl;
    return globalThis.fetch;
  }

  function setUnauthorizedHandler(handler) {
    unauthorizedHandler = typeof handler === 'function' ? handler : null;
  }

  function getSessionGeneration() {
    return sessionGeneration;
  }

  function getCsrfToken() {
    return csrfToken;
  }

  function isAuthenticated() {
    return authenticated;
  }

  function setSessionAuth({ csrf = '', incrementGeneration = false } = {}) {
    if (incrementGeneration) {
      sessionGeneration += 1;
    }
    csrfToken = typeof csrf === 'string' ? csrf : '';
    authenticated = true;
    return sessionGeneration;
  }

  function clearSessionAuth({ incrementGeneration = true } = {}) {
    csrfToken = '';
    authenticated = false;
    if (incrementGeneration) {
      sessionGeneration += 1;
    }
    return sessionGeneration;
  }

  async function request(path, options = {}) {
    const {
      method = 'GET',
      body,
      query,
      signal,
      csrf,
      skipAuthResetOn401 = false,
    } = options;

    const upperMethod = method.toUpperCase();
    const requestGeneration = sessionGeneration;
    const hadSession = authenticated;
    const url = buildApiUrl(path, query);

    const headers = {};
    if (upperMethod !== 'GET' && upperMethod !== 'HEAD') {
      headers['Content-Type'] = 'application/json';
      const tokenToSend = csrf !== undefined ? csrf : csrfToken;
      if (tokenToSend) {
        headers['X-CSRF-Token'] = tokenToSend;
      }
    }

    const fetchFn = resolveFetch();
    let response;
    try {
      response = await fetchFn(url, {
        method: upperMethod,
        credentials: 'same-origin',
        headers,
        body:
          upperMethod === 'GET' || upperMethod === 'HEAD'
            ? undefined
            : JSON.stringify(body === undefined ? {} : body),
        signal,
      });
    } catch (err) {
      if (isAbortError(err) || signal?.aborted) {
        if (err instanceof Error) throw err;
        throw new DOMException('Aborted', 'AbortError');
      }
      throw new ApiError({
        kind: 'network',
        status: 0,
        code: 'network_error',
        message: 'Chưa kết nối được dịch vụ. Dữ liệu chưa lưu vẫn được giữ trên màn hình.',
        cause: err,
      });
    }

    if (requestGeneration !== sessionGeneration || signal?.aborted) {
      throw new ApiError({
        kind: 'stale',
        status: response.status,
        code: 'stale_session_generation',
        message: 'Phản hồi cũ đã bị hủy do phiên hoặc thành viên vừa thay đổi.',
      });
    }

    const parsed = await safeParseJson(response);

    if (requestGeneration !== sessionGeneration || signal?.aborted) {
      throw new ApiError({
        kind: 'stale',
        status: response.status,
        code: 'stale_session_generation',
        message: 'Phản hồi cũ đã bị hủy do phiên hoặc thành viên vừa thay đổi.',
      });
    }

    if (!response.ok) {
      const kind = classifyHttpStatus(response.status);
      const serverMsg = parsed && typeof parsed === 'object' ? parsed.error : '';
      const serverCode = parsed && typeof parsed === 'object' ? parsed.code || '' : '';
      const fallbackMessage =
        response.status === 401
          ? 'Phiên đã hết hạn hoặc chưa đăng nhập. Vui lòng đăng nhập lại.'
          : response.status === 403
            ? 'Bạn không có quyền hoặc phiên thao tác chưa hợp lệ.'
            : response.status >= 500
              ? 'Dịch vụ tạm thời gián đoạn. Vui lòng thử lại sau giây lát.'
              : 'Chưa thể hoàn thành thao tác.';

      if (response.status === 401 && hadSession && !skipAuthResetOn401 && requestGeneration === sessionGeneration) {
        clearSessionAuth({ incrementGeneration: true });
        if (unauthorizedHandler) {
          unauthorizedHandler({ failedGeneration: requestGeneration, path: url });
        }
      }

      throw new ApiError({
        kind,
        status: response.status,
        code: serverCode,
        message: serverMsg || fallbackMessage,
        details: parsed,
      });
    }

    if (parsed === null) {
      throw new ApiError({
        kind: 'server',
        status: response.status,
        code: 'invalid_json',
        message: 'Phản hồi từ dịch vụ không đúng định dạng JSON.',
      });
    }

    return parsed;
  }

  return {
    request,
    getSessionGeneration,
    getCsrfToken,
    isAuthenticated,
    setSessionAuth,
    clearSessionAuth,
    setUnauthorizedHandler,
  };
}

export const apiClient = createApiClient();
