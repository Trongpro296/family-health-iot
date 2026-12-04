import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  ApiError,
  apiClient as defaultClient,
  createIntentStore,
  createPortalApi,
  isAbortError,
} from '../api/index.js';
import { queryKeys, resetSessionCache, switchMemberCache } from './queryClient.js';
import { SessionContext } from './sessionContext.js';

const DEFAULT_SESSION_POLL_MS = 30_000;

export default function SessionProvider({
  children,
  client = defaultClient,
  intents: providedIntents,
  sessionPollIntervalMs = DEFAULT_SESSION_POLL_MS,
}) {
  const queryClient = useQueryClient();
  const [intentStore] = useState(() => providedIntents || createIntentStore());
  const api = useMemo(() => createPortalApi(client), [client]);

  const [bootstrap, setBootstrap] = useState(null);
  const [session, setSession] = useState(null);
  const [sessionGeneration, setSessionGeneration] = useState(() => client.getSessionGeneration());
  const [selectedMemberId, setSelectedMemberId] = useState('');
  const [selectionCleared, setSelectionCleared] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [errorKind, setErrorKind] = useState(null);
  const [networkNotice, setNetworkNotice] = useState('');
  const [sessionNotice, setSessionNotice] = useState('');
  const [serverTimeOffsetMs, setServerTimeOffsetMs] = useState(0);

  const stateRef = useRef({
    sessionGeneration: client.getSessionGeneration(),
    siteId: '',
    selectedMemberId: '',
  });
  useEffect(() => {
    stateRef.current = {
      sessionGeneration,
      siteId: session?.context?.site_id || '',
      selectedMemberId,
    };
  }, [sessionGeneration, session, selectedMemberId]);

  const handleUnauthorized = useCallback(
    async (reasonMessage = 'Phiên đã hết hạn hoặc bị thu hồi. Vui lòng đăng nhập lại.') => {
      intentStore.clearAll();
      setSession(null);
      setSelectedMemberId('');
      setSelectionCleared(false);
      setServerTimeOffsetMs(0);
      setSessionGeneration(client.getSessionGeneration());
      setNetworkNotice('');
      setSessionNotice(reasonMessage);
      setError('');
      setErrorKind(null);
      await resetSessionCache(queryClient);
    },
    [client, intentStore, queryClient],
  );

  useEffect(() => {
    client.setUnauthorizedHandler(() => {
      void handleUnauthorized();
    });
    return () => {
      client.setUnauthorizedHandler(null);
    };
  }, [client, handleUnauthorized]);

  const updateServerTime = useCallback((serverTimeIso) => {
    if (!serverTimeIso) return;
    const serverMs = Date.parse(serverTimeIso);
    if (!Number.isFinite(serverMs)) return;
    setServerTimeOffsetMs(serverMs - Date.now());
  }, []);

  const applyAuthenticatedSession = useCallback(
    async (data) => {
      intentStore.clearAll();
      await resetSessionCache(queryClient);
      const nextGen = client.setSessionAuth({
        csrf: data?.csrf || '',
        incrementGeneration: true,
      });
      setSessionGeneration(nextGen);
      setSession(data);
      setSelectedMemberId('');
      setSelectionCleared(false);
      setServerTimeOffsetMs(0);
      setError('');
      setErrorKind(null);
      setNetworkNotice('');
      setSessionNotice('');
      return data;
    },
    [client, intentStore, queryClient],
  );

  const restoreSessionOnce = useCallback(
    async (signal) => {
      const bootData = await api.session.getBootstrap({ signal });
      setBootstrap(bootData);
      queryClient.setQueryData(queryKeys.bootstrap(), bootData);

      try {
        const sessData = await api.session.getSession({ signal });
        const nextGen = client.setSessionAuth({
          csrf: sessData?.csrf || '',
          incrementGeneration: false,
        });
        setSessionGeneration(nextGen);
        setSession(sessData);
        setError('');
        setErrorKind(null);
        setNetworkNotice('');
        setSessionNotice('');
      } catch (err) {
        if (isAbortError(err)) throw err;
        if (err instanceof ApiError && err.isAuthError) {
          client.clearSessionAuth({ incrementGeneration: false });
          setSession(null);
        } else if (err instanceof ApiError && err.isNetworkError) {
          setNetworkNotice(err.message);
        } else {
          setError(err.message || 'Chưa kiểm tra được phiên làm việc.');
          setErrorKind(err?.kind || 'client');
        }
      }
    },
    [api, client, queryClient],
  );

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    async function loadInitial() {
      try {
        await restoreSessionOnce(controller.signal);
      } catch (err) {
        if (!active || isAbortError(err)) return;
        if (err instanceof ApiError && err.isNetworkError) {
          setNetworkNotice(err.message);
        }
        setError(err.message || 'Chưa kết nối được dịch vụ.');
        setErrorKind(err instanceof ApiError ? err.kind : 'network');
      } finally {
        if (active) setLoading(false);
      }
    }

    void loadInitial();
    return () => {
      active = false;
      controller.abort();
    };
  }, [restoreSessionOnce]);

  const retryBootstrap = useCallback(async () => {
    setError('');
    setErrorKind(null);
    setNetworkNotice('');
    setLoading(true);
    try {
      await restoreSessionOnce();
    } catch (err) {
      if (!isAbortError(err)) {
        if (err instanceof ApiError && err.isNetworkError) {
          setNetworkNotice(err.message);
        }
        setError(err.message || 'Chưa kết nối được dịch vụ.');
        setErrorKind(err instanceof ApiError ? err.kind : 'network');
      }
    } finally {
      setLoading(false);
    }
  }, [restoreSessionOnce]);

  // Passive session peek (`auth.peek` on server) — does NOT extend idle TTL.
  const hasSession = Boolean(session);
  useEffect(() => {
    if (!hasSession || !sessionPollIntervalMs || sessionPollIntervalMs <= 0) {
      return undefined;
    }
    let active = true;
    let inFlight = false;
    const controller = new AbortController();
    const timer = setInterval(async () => {
      if (!active || inFlight || !client.isAuthenticated()) return;
      inFlight = true;
      try {
        const data = await api.session.getSession({ signal: controller.signal });
        if (!active) return;
        client.setSessionAuth({
          csrf: data?.csrf || client.getCsrfToken(),
          incrementGeneration: false,
        });
        setSession(data);
        setNetworkNotice('');
      } catch (err) {
        if (!active || isAbortError(err)) return;
        if (err instanceof ApiError && err.isStaleGeneration) return;
        if (err instanceof ApiError && err.isAuthError) {
          return; // Handled via onUnauthorized
        }
        setNetworkNotice(
          err?.message || 'Chưa kiểm tra được kết nối. Dữ liệu chưa lưu vẫn được giữ trên màn hình.',
        );
      } finally {
        inFlight = false;
      }
    }, sessionPollIntervalMs);

    return () => {
      active = false;
      clearInterval(timer);
      controller.abort();
    };
  }, [api, client, hasSession, sessionPollIntervalMs]);

  const selectMember = useCallback(
    async (nextMemberId) => {
      const { generation, siteId, selectedMemberId: prevMemberId } = {
        generation: stateRef.current.sessionGeneration,
        siteId: stateRef.current.siteId,
        selectedMemberId: stateRef.current.selectedMemberId,
      };
      const normalized = nextMemberId || '';
      if (prevMemberId && prevMemberId !== normalized) {
        await switchMemberCache(queryClient, {
          generation,
          siteId,
          previousMemberId: prevMemberId,
          nextMemberId: normalized,
        });
      }
      setSelectionCleared(!normalized);
      setSelectedMemberId(normalized);
    },
    [queryClient],
  );

  const clearSelectedMember = useCallback(async () => {
    const { generation, siteId, selectedMemberId: prevMemberId } = stateRef.current;
    setSelectionCleared(true);
    setSelectedMemberId('');
    if (prevMemberId) {
      await switchMemberCache(queryClient, {
        generation,
        siteId,
        previousMemberId: prevMemberId,
        nextMemberId: '',
      });
    }
  }, [queryClient]);

  const openDemo = useCallback(async () => {
    if (busy) return null;
    setBusy(true);
    setError('');
    setErrorKind(null);
    setNetworkNotice('');
    try {
      const data = await api.session.openDemo();
      return await applyAuthenticatedSession(data);
    } catch (err) {
      if (err instanceof ApiError && err.isNetworkError) {
        setNetworkNotice(err.message);
      }
      setError(err.message || 'Chưa mở được phiên minh họa.');
      setErrorKind(err instanceof ApiError ? err.kind : 'client');
      return null;
    } finally {
      setBusy(false);
    }
  }, [api, applyAuthenticatedSession, busy]);

  const login = useCallback(
    async ({ login: username, password }) => {
      if (busy) return null;
      setBusy(true);
      setError('');
      setErrorKind(null);
      setNetworkNotice('');
      try {
        const data = await api.session.login({ login: username, password });
        return await applyAuthenticatedSession(data);
      } catch (err) {
        if (err instanceof ApiError && err.isNetworkError) {
          setNetworkNotice(err.message);
        }
        setError(err.message || 'Chưa đăng nhập được.');
        setErrorKind(err instanceof ApiError ? err.kind : 'client');
        return null;
      } finally {
        setBusy(false);
      }
    },
    [api, applyAuthenticatedSession, busy],
  );

  const logout = useCallback(async () => {
    if (busy) return false;
    setBusy(true);
    setError('');
    setErrorKind(null);
    setNetworkNotice('');
    try {
      try {
        await api.session.logout();
      } catch (err) {
        if (!(err instanceof ApiError && err.isAuthError)) {
          throw err;
        }
      }
      intentStore.clearAll();
      const nextGen = client.clearSessionAuth({ incrementGeneration: true });
      setSessionGeneration(nextGen);
      setSession(null);
      setSelectedMemberId('');
      setSelectionCleared(false);
      setServerTimeOffsetMs(0);
      setSessionNotice('Đã đăng xuất an toàn và xóa dữ liệu phiên khỏi giao diện.');
      await resetSessionCache(queryClient);
      return true;
    } catch (err) {
      if (err instanceof ApiError && err.isNetworkError) {
        setNetworkNotice(err.message);
      }
      setError(err.message || 'Lỗi kết nối khi đăng xuất.');
      setErrorKind(err instanceof ApiError ? err.kind : 'client');
      return false;
    } finally {
      setBusy(false);
    }
  }, [api, busy, client, intentStore, queryClient]);

  const refreshSession = useCallback(async () => {
    setError('');
    setErrorKind(null);
    try {
      const data = await api.session.getSession();
      const nextGen = client.setSessionAuth({
        csrf: data?.csrf || client.getCsrfToken(),
        incrementGeneration: false,
      });
      setSessionGeneration(nextGen);
      setSession(data);
      setNetworkNotice('');
      return data;
    } catch (err) {
      if (err instanceof ApiError && err.isNetworkError) {
        setNetworkNotice(err.message);
      }
      if (!(err instanceof ApiError && err.isAuthError)) {
        setError(err.message || 'Chưa kiểm tra được phiên.');
        setErrorKind(err instanceof ApiError ? err.kind : 'client');
      }
      return null;
    }
  }, [api, client]);

  const dismissNetworkNotice = useCallback(() => {
    setNetworkNotice('');
  }, []);

  const dismissSessionNotice = useCallback(() => {
    setSessionNotice('');
  }, []);

  const clearError = useCallback(() => {
    setError('');
    setErrorKind(null);
  }, []);

  const siteId = session?.context?.site_id || '';
  const hasCsrf = Boolean(session?.csrf || client.getCsrfToken());

  const value = useMemo(
    () => ({
      api,
      client,
      intents: intentStore,
      bootstrap,
      session,
      siteId,
      sessionGeneration,
      isAuthenticated: Boolean(session),
      hasCsrf,
      isRestoring: loading,
      loading,
      busy,
      error,
      errorKind,
      networkNotice,
      sessionNotice,
      serverTimeOffsetMs,
      selectedMemberId,
      selectionCleared,
      selectMember,
      clearSelectedMember,
      openDemo,
      login,
      logout,
      refreshSession,
      retryBootstrap,
      updateServerTime,
      dismissNetworkNotice,
      dismissSessionNotice,
      clearError,
    }),
    [
      api,
      bootstrap,
      busy,
      clearError,
      client,
      dismissNetworkNotice,
      dismissSessionNotice,
      error,
      errorKind,
      hasCsrf,
      intentStore,
      loading,
      login,
      logout,
      networkNotice,
      openDemo,
      refreshSession,
      retryBootstrap,
      selectMember,
      clearSelectedMember,
      selectedMemberId,
      selectionCleared,
      serverTimeOffsetMs,
      session,
      sessionGeneration,
      sessionNotice,
      siteId,
      updateServerTime,
    ],
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}
