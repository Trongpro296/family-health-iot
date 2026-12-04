import { TERMINAL_MEASUREMENT_STATES } from '../../api/index.js';

export const ROUTINE_SCHEMA_VERSION = 'family-routine-v1';
export const INTAKE_SCHEMA_VERSION = 'respiratory-intake-draft-v1';

export const VISIT_STATUS_LABELS = {
  draft: 'Bản nháp',
  submitted: 'Đã ghi nhận · Chờ đo',
  waiting_measurement: 'Đang chờ thiết bị / đo',
  evaluating: 'Đang phân tích kết quả',
  needs_remeasure: 'Cần đo lại',
  completed: 'Đã có kết quả',
  cancelled: 'Đã hủy',
  out_of_scope: 'Ngoài phạm vi quy tắc',
};

export const VISIT_STATUS_TONES = {
  draft: 'warning',
  submitted: 'info',
  waiting_measurement: 'info',
  evaluating: 'info',
  needs_remeasure: 'warning',
  completed: 'techOk',
  cancelled: 'neutral',
  out_of_scope: 'warning',
};

export const SCOPE_REASON_LABELS = {
  minor: 'Hồ sơ dưới 18 tuổi',
  unknown_age: 'Chưa rõ thông tin tuổi',
  age_unknown: 'Chưa rõ thông tin tuổi',
  pregnancy_or_postpartum: 'Đang mang thai hoặc hậu sản',
  home_oxygen_therapy: 'Đang dùng oxy hỗ trợ tại nhà',
};

export const OPEN_CONTINUABLE_STATUSES = new Set([
  'draft',
  'submitted',
  'waiting_measurement',
  'evaluating',
  'needs_remeasure',
]);

export function formatShortVisitId(id) {
  if (!id) return '—';
  const str = String(id);
  if (!str.startsWith('asm_')) return str;
  const suffix = str.slice(4).replace(/[^a-zA-Z0-9]/g, '').slice(-8).toUpperCase();
  if (!suffix) return '—';
  return `LS-${suffix.length > 4 ? `${suffix.slice(0, -4)}-${suffix.slice(-4)}` : suffix}`;
}

export function isOpenTrackingVisit(visit) {
  return Boolean(visit && OPEN_CONTINUABLE_STATUSES.has(visit.status));
}

export function hasActiveMeasurementRequest(visit, requests = []) {
  if (visit?.active_request_id) return true;
  return (requests || []).some((req) => req && !TERMINAL_MEASUREMENT_STATES.has(req.state));
}

export function isQuestionVisible(question, answers) {
  const cond = question?.show_if;
  if (!cond) return true;
  const target = answers?.[cond.question];
  if (!target) return false;
  if (typeof cond.equals === 'boolean') {
    return target.type === 'boolean' && target.value === cond.equals;
  }
  return (target.type === 'choice' || target.type === 'text') && target.value === cond.equals;
}

export function pruneDraftAnswers(questions, rawAnswers) {
  if (!Array.isArray(questions) || questions.length === 0) {
    return rawAnswers && typeof rawAnswers === 'object' ? { ...rawAnswers } : {};
  }
  const source = rawAnswers && typeof rawAnswers === 'object' ? rawAnswers : {};
  const kept = {};
  for (const q of questions) {
    if (!q?.id) continue;
    if (!isQuestionVisible(q, kept)) continue;
    if (source[q.id] !== undefined) {
      kept[q.id] = source[q.id];
    }
  }
  return kept;
}

export function todayVnDate(now = new Date()) {
  const vn = new Date(now.getTime() + 7 * 3600_000);
  return vn.toISOString().slice(0, 10);
}

export function isoToVnLocalInput(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  const vn = new Date(d.getTime() + 7 * 3600_000);
  return vn.toISOString().slice(0, 16);
}

export function parseOnsetToForm(onset) {
  const safe = onset || { precision: 'unknown', value: null, source: 'reported' };
  const mode =
    safe.precision === 'date' || safe.precision === 'instant' ? safe.precision : 'unknown';
  return {
    onsetMode: mode,
    onsetDate: mode === 'date' ? String(safe.value || '') : '',
    onsetInstant: mode === 'instant' ? isoToVnLocalInput(safe.value) : '',
  };
}

export function buildOnsetPayload({ onsetMode, onsetDate, onsetInstant }) {
  if (!onsetMode || onsetMode === 'unknown') {
    return { valid: true, onset: { precision: 'unknown', value: null, source: 'reported' }, error: '' };
  }
  if (onsetMode === 'date') {
    const trimmed = String(onsetDate || '').trim();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(trimmed)) {
      return {
        valid: false,
        onset: null,
        error: 'Vui lòng chọn ngày bắt đầu triệu chứng hoặc chuyển sang Chưa rõ.',
      };
    }
    return { valid: true, onset: { precision: 'date', value: trimmed, source: 'reported' }, error: '' };
  }
  if (onsetMode === 'instant') {
    const trimmed = String(onsetInstant || '').trim();
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(trimmed)) {
      return {
        valid: false,
        onset: null,
        error: 'Vui lòng chọn ngày giờ bắt đầu (UTC+7) hoặc chuyển sang Chưa rõ.',
      };
    }
    return {
      valid: true,
      onset: { precision: 'instant', value: `${trimmed}:00+07:00`, source: 'reported' },
      error: '',
    };
  }
  return { valid: false, onset: null, error: 'Thời điểm khởi phát chưa hợp lệ.' };
}

export function formatOnsetLabel(onset) {
  if (!onset || onset.precision === 'unknown' || !onset.value) {
    return 'Chưa rõ / không nhớ';
  }
  if (onset.precision === 'date') {
    return `Ngày ${String(onset.value).split('-').reverse().join('/')}`;
  }
  const d = new Date(onset.value);
  if (Number.isNaN(d.getTime())) return String(onset.value);
  return `${d.toLocaleString('vi-VN', {
    timeZone: 'Asia/Ho_Chi_Minh',
    dateStyle: 'short',
    timeStyle: 'short',
  })} (UTC+7)`;
}

export function buildRoutineAnswers({ timeOfDay = '', activityContext = '', selfNote = '' }) {
  const answers = {};
  if (timeOfDay) {
    answers.time_of_day = { type: 'choice', value: timeOfDay };
  }
  if (activityContext) {
    answers.activity_context = { type: 'choice', value: activityContext };
  }
  const trimmedNote = String(selfNote || '').trim();
  if (trimmedNote) {
    answers.self_note = { type: 'text', value: trimmedNote };
  }
  return answers;
}

export function formatAnswerSummary(question, ans) {
  if (!ans) return { label: 'Chưa trả lời', tone: 'warning' };
  if (ans.type === 'unknown') return { label: 'Chưa rõ', tone: 'neutral' };
  if (ans.type === 'boolean') {
    return ans.value ? { label: 'Có', tone: 'info' } : { label: 'Không', tone: 'neutral' };
  }
  if (ans.type === 'choice') {
    const opt = question?.options?.find((o) => o.value === ans.value);
    return { label: opt ? opt.label : String(ans.value), tone: 'neutral' };
  }
  if (ans.type === 'text') {
    return { label: String(ans.value || ''), tone: 'neutral' };
  }
  return { label: String(ans.value ?? '—'), tone: 'neutral' };
}

export function formatVisitTimestamp(iso) {
  if (!iso) return 'Chưa rõ thời gian';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return 'Chưa rõ thời gian';
  return d.toLocaleString('vi-VN', {
    timeZone: 'Asia/Ho_Chi_Minh',
    dateStyle: 'short',
    timeStyle: 'short',
  });
}
