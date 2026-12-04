import { useContext } from 'react';
import { SessionContext } from '../app/sessionContext.js';

export function useOptionalSession() {
  return useContext(SessionContext);
}

export function useSession() {
  const ctx = useContext(SessionContext);
  if (!ctx) {
    throw new Error('useSession must be rendered inside SessionProvider.');
  }
  return ctx;
}
