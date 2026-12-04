export const DEV_ORIGIN = 'http://127.0.0.1:5175';
export const FIXTURE_ORIGIN = 'http://127.0.0.1:8601';

/**
 * Rewrite only the exact An Tâm Vite dev origin to the isolated RAM fixture
 * backend origin so Host/Origin/CSRF checks stay strict and foreign origins fail.
 */
export function rewriteDevProxyOrigin(
  originHeader,
  allowedOrigin = DEV_ORIGIN,
  targetOrigin = FIXTURE_ORIGIN,
) {
  if (!originHeader) {
    return null;
  }
  if (originHeader === allowedOrigin) {
    return targetOrigin;
  }
  return originHeader;
}
