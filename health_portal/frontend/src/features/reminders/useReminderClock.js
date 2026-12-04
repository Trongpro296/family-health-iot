import { useEffect, useState } from 'react';

export const REMINDER_TICK_INTERVAL_MS = 60_000;

/**
 * Pure in-memory UTC+7 reminder clock adjusted by server_time offset.
 * Never triggers /api/session or background network requests, ensuring idle
 * session expiry is NEVER artificially prolonged by the 60s clock tick.
 */
export function useReminderClock({
  enabled = true,
  serverTimeOffsetMs = 0,
  intervalMs = REMINDER_TICK_INTERVAL_MS,
} = {}) {
  const [nowTickMs, setNowTickMs] = useState(() => Date.now());

  useEffect(() => {
    if (!enabled) return undefined;
    const timer = globalThis.setInterval(() => {
      setNowTickMs(Date.now());
    }, intervalMs);
    return () => {
      globalThis.clearInterval(timer);
    };
  }, [enabled, intervalMs]);

  return {
    serverNowMs: nowTickMs + (Number.isFinite(serverTimeOffsetMs) ? serverTimeOffsetMs : 0),
  };
}
