export function getRoleMeta(session) {
  const role = session?.context?.role === 'admin' ? 'admin' : session?.context?.role === 'operator' ? 'operator' : '';
  const isAdmin = role === 'admin';
  const isOperator = role === 'operator';
  return {
    role,
    isAdmin,
    isOperator,
    label: isAdmin ? 'Quản trị viên (admin)' : isOperator ? 'Người vận hành (operator)' : 'Chưa xác thực',
    shortLabel: isAdmin ? 'Admin' : isOperator ? 'Operator' : 'Chưa mở phiên',
    tone: isAdmin ? 'info' : 'neutral',
  };
}

export function canApproveDeletion(session) {
  return Boolean(session && getRoleMeta(session).isAdmin);
}

export function canViewDeletionJobs(session) {
  return Boolean(session && getRoleMeta(session).isAdmin);
}

/**
 * Prevents open-redirect or /login -> /login redirect loops after sign-in.
 */
export function sanitizeReturnTo(target) {
  if (typeof target !== 'string') return '/overview';
  const trimmed = target.trim();
  if (!trimmed.startsWith('/') || trimmed.startsWith('//')) {
    return '/overview';
  }
  const pathOnly = trimmed.split('?')[0];
  if (pathOnly === '/login' || pathOnly === '/') {
    return '/overview';
  }
  return trimmed;
}
