export function formatShortMemberId(id) {
  if (!id) return '—';
  const str = String(id);
  if (!str.startsWith('pat_')) return str;
  const suffix = str.slice(4).replace(/[^a-zA-Z0-9]/g, '').slice(-8).toUpperCase();
  if (!suffix) return '—';
  return `HS-${suffix.length > 4 ? `${suffix.slice(0, -4)}-${suffix.slice(-4)}` : suffix}`;
}
