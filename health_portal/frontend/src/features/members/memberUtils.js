import { formatShortMemberId } from '../../components/ui/memberFormat.js';

export const API_OVERVIEW_LIMIT = 100;
export const API_SEARCH_LIMIT = 50;

export function getInitials(name) {
  const parts = String(name || '').trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'TV';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[parts.length - 2][0]}${parts[parts.length - 1][0]}`.toUpperCase();
}

export function formatBirthLabel(birth) {
  if (!birth) return 'Chưa rõ năm sinh';
  if (typeof birth === 'string') return birth;
  if (birth.precision === 'year' && birth.value) return `Sinh năm ${birth.value}`;
  if (birth.precision === 'date' && typeof birth.value === 'string') {
    return `Sinh ngày ${birth.value.split('-').reverse().join('/')}`;
  }
  return 'Chưa rõ năm sinh';
}

export function formatBirthShort(birth) {
  if (!birth) return 'Chưa rõ';
  if (typeof birth === 'string') return birth;
  if (birth.precision === 'year' && birth.value) return String(birth.value);
  if (birth.precision === 'date' && typeof birth.value === 'string') {
    return birth.value.split('-').reverse().join('/');
  }
  return 'Chưa rõ';
}

export function formatDateTimeParts(iso) {
  if (!iso) return { date: 'Chưa có lần đo', time: '—' };
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return { date: 'Chưa có thời gian', time: '—' };
  return {
    date: dt.toLocaleDateString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh' }),
    time: dt.toLocaleTimeString('vi-VN', {
      timeZone: 'Asia/Ho_Chi_Minh',
      hour: '2-digit',
      minute: '2-digit',
    }),
  };
}

export function normalizeMember(raw) {
  const { date, time } = formatDateTimeParts(raw?.last_measurement_at);
  const consentGranted =
    typeof raw?.consent?.granted === 'boolean'
      ? raw.consent.granted
      : typeof raw?.consent_granted === 'boolean'
        ? raw.consent_granted
        : true;

  return {
    id: raw._id,
    name: raw.display_name || 'Thành viên',
    birthRaw: raw.birth || null,
    birth: formatBirthShort(raw.birth),
    birthLabel: formatBirthLabel(raw.birth),
    version: raw.version,
    status: raw.status || 'active',
    consent_granted: consentGranted,
    shortId: formatShortMemberId(raw._id),
    initials: getInitials(raw.display_name),
    pulse: '—',
    oxygen: '—',
    temp: '—',
    time,
    date,
    lastMeasurementAt: raw?.last_measurement_at || null,
    reminder: raw.family_reminder || null,
    privacyRequest: raw.family_privacy_request || null,
    isSample: false,
  };
}

export function findDuplicateNameSet(members) {
  const counts = new Map();
  for (const m of members || []) {
    const key = String(m.name || '').normalize('NFKC').trim().toLocaleLowerCase('vi');
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  return new Set([...counts.entries()].filter(([, n]) => n > 1).map(([k]) => k));
}

export function isDuplicateName(member, duplicateSet) {
  const key = String(member?.name || '').normalize('NFKC').trim().toLocaleLowerCase('vi');
  return Boolean(key && duplicateSet?.has(key));
}

export function validateAndBuildBirth({ mode, year, dateValue, today = new Date() }) {
  if (mode === 'unknown') {
    return { valid: true, birth: null, error: '' };
  }
  const currentYear = today.getFullYear();
  if (mode === 'year') {
    const num = Number(year);
    if (!Number.isInteger(num) || num < currentYear - 130 || num > currentYear) {
      return {
        valid: false,
        birth: null,
        error: `Năm sinh phải là số nguyên từ ${currentYear - 130} đến ${currentYear}.`,
      };
    }
    return { valid: true, birth: { precision: 'year', value: num }, error: '' };
  }
  if (mode === 'date') {
    const trimmed = String(dateValue || '').trim();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(trimmed)) {
      return {
        valid: false,
        birth: null,
        error: 'Ngày sinh phải đúng định dạng YYYY-MM-DD.',
      };
    }
    const parsed = new Date(`${trimmed}T00:00:00`);
    const [y, m, d] = trimmed.split('-').map(Number);
    if (
      Number.isNaN(parsed.getTime()) ||
      parsed.getFullYear() !== y ||
      parsed.getMonth() + 1 !== m ||
      parsed.getDate() !== d
    ) {
      return { valid: false, birth: null, error: 'Ngày sinh không tồn tại trên lịch.' };
    }
    const todayStr = today.toISOString().slice(0, 10);
    if (trimmed > todayStr || y < currentYear - 130) {
      return {
        valid: false,
        birth: null,
        error: 'Ngày sinh không được ở tương lai hoặc quá 130 năm.',
      };
    }
    return { valid: true, birth: { precision: 'date', value: trimmed }, error: '' };
  }
  return { valid: false, birth: null, error: 'Chế độ thông tin sinh chưa hợp lệ.' };
}
