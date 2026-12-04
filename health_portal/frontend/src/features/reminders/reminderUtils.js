export const WEEKDAY_OPTIONS = [
  { value: 0, label: 'T2', full: 'Thứ 2' },
  { value: 1, label: 'T3', full: 'Thứ 3' },
  { value: 2, label: 'T4', full: 'Thứ 4' },
  { value: 3, label: 'T5', full: 'Thứ 5' },
  { value: 4, label: 'T6', full: 'Thứ 6' },
  { value: 5, label: 'T7', full: 'Thứ 7' },
  { value: 6, label: 'CN', full: 'Chủ nhật' },
];

export const DEFAULT_REMINDER_PREF = {
  enabled: false,
  time: '08:00',
  weekdays: [0, 1, 2, 3, 4, 5, 6],
};

const TIME_RE = /^(?:[01]\d|2[0-3]):[0-5]\d$/;

/**
 * Converts a UTC millisecond timestamp into UTC+7 (Asia/Ho_Chi_Minh) calendar parts,
 * using `0 = Monday .. 6 = Sunday` to match `iot_lab/family_tracking.py`.
 */
export function toVnClockParts(utcMs = Date.now()) {
  const safeMs = Number.isFinite(utcMs) ? utcMs : Date.now();
  const shifted = new Date(safeMs + 7 * 3600_000);
  return {
    vnDate: shifted.toISOString().slice(0, 10),
    hhmm: shifted.toISOString().slice(11, 16),
    weekday: (shifted.getUTCDay() + 6) % 7,
  };
}

export function toVnDayFromIso(iso) {
  if (!iso) return '';
  const ms = Date.parse(iso);
  if (!Number.isFinite(ms)) return '';
  return toVnClockParts(ms).vnDate;
}

export function formatReminderFormState(reminder) {
  if (!reminder || typeof reminder !== 'object') {
    return {
      enabled: false,
      time: DEFAULT_REMINDER_PREF.time,
      weekdays: [...DEFAULT_REMINDER_PREF.weekdays],
    };
  }
  const days = Array.isArray(reminder.weekdays)
    ? Array.from(
        new Set(
          reminder.weekdays.filter((d) => Number.isInteger(d) && d >= 0 && d <= 6),
        ),
      ).sort((a, b) => a - b)
    : [...DEFAULT_REMINDER_PREF.weekdays];
  return {
    enabled: Boolean(reminder.enabled),
    time: TIME_RE.test(String(reminder.time || '')) ? String(reminder.time) : DEFAULT_REMINDER_PREF.time,
    weekdays: days.length > 0 ? days : [...DEFAULT_REMINDER_PREF.weekdays],
  };
}

export function validateReminderInput({ enabled, time, weekdays }) {
  if (typeof enabled !== 'boolean') {
    return { valid: false, payload: null, error: 'Trạng thái bật/tắt chưa hợp lệ.' };
  }
  const cleanTime = String(time || '').trim();
  if (!TIME_RE.test(cleanTime)) {
    return { valid: false, payload: null, error: 'Giờ nhắc cần đúng định dạng HH:MM (00:00–23:59).' };
  }
  if (!Array.isArray(weekdays) || weekdays.length === 0) {
    return { valid: false, payload: null, error: 'Chọn ít nhất một ngày trong tuần (T2–CN).' };
  }
  const uniqueDays = [];
  for (const d of weekdays) {
    if (!Number.isInteger(d) || d < 0 || d > 6) {
      return { valid: false, payload: null, error: 'Ngày trong tuần không hợp lệ.' };
    }
    if (!uniqueDays.includes(d)) uniqueDays.push(d);
  }
  uniqueDays.sort((a, b) => a - b);

  return {
    valid: true,
    payload: {
      enabled,
      time: cleanTime,
      weekdays: uniqueDays,
    },
    error: '',
  };
}

/**
 * Evaluates whether a member's reminder is currently due using synchronized
 * server time (UTC+7), matching `app.js` `dueReminders()` rules:
 * - enabled === true
 * - today's weekday in weekdays AND hhmm >= reminder.time
 * - acknowledged_date !== today UTC+7
 * - snoozed_until <= serverNowMs (or unset)
 */
export function isReminderDue(member, serverNowMs = Date.now()) {
  const r = member?.reminder;
  if (!r || r.enabled !== true) return false;
  if (!TIME_RE.test(String(r.time || ''))) return false;
  if (!Array.isArray(r.weekdays) || r.weekdays.length === 0) return false;

  const { vnDate, hhmm, weekday } = toVnClockParts(serverNowMs);
  if (!r.weekdays.includes(weekday)) return false;
  if (hhmm < r.time) return false;
  if (r.acknowledged_date === vnDate) return false;

  if (r.snoozed_until) {
    const snoozeMs = Date.parse(r.snoozed_until);
    if (Number.isFinite(snoozeMs) && snoozeMs > serverNowMs) {
      return false;
    }
  }

  return true;
}

export function computeDueReminders(members = [], serverNowMs = Date.now()) {
  return (members || []).filter((m) => isReminderDue(m, serverNowMs));
}

export function formatReminderSummary(reminder) {
  if (!reminder || !reminder.enabled) {
    return 'Chưa bật lịch nhắc';
  }
  const dayNames = (reminder.weekdays || [])
    .map((idx) => WEEKDAY_OPTIONS.find((w) => w.value === idx)?.label)
    .filter(Boolean);
  return `Đang bật · ${reminder.time} (UTC+7)${dayNames.length ? ` · ${dayNames.join(', ')}` : ''}`;
}
