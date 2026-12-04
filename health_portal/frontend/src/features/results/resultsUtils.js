export const RESULTS_PAGE_SIZE = 5;

export const OUTCOME_LABELS = {
  usable: 'Đủ 3 chỉ số',
  partial: 'Đủ một phần chỉ số',
  quality_failed: 'Tín hiệu chưa đạt · Cần đo lại',
  cancelled: 'Đã hủy',
  out_of_scope: 'Ngoài phạm vi',
};

export const OUTCOME_TONES = {
  usable: 'techOk',
  partial: 'warning',
  quality_failed: 'warning',
  cancelled: 'neutral',
  out_of_scope: 'neutral',
};

export const REJECTION_REASON_LABELS = {
  surface_temperature_missing_or_unstable: 'Nhiệt độ bề mặt chưa đủ số mẫu hoặc chưa ổn định',
  low_snr: 'Tín hiệu quang học yếu hoặc nhiễu chuyển động',
  insufficient_peaks: 'Chưa đủ nhịp ổn định để tính BPM',
  spo2_low_snr: 'Tín hiệu RED/IR chưa đủ ổn định để ước tính SpO₂',
  no_valid_window: 'Không tìm thấy cửa sổ tín hiệu đạt chuẩn kỹ thuật',
  motion_artifact: 'Nhiễu rung tay trong lúc thu mẫu',
};

export const JOURNAL_TIME_OPTIONS = [
  { value: '', label: 'Chưa ghi nhận' },
  { value: 'morning', label: 'Buổi sáng' },
  { value: 'afternoon', label: 'Buổi chiều' },
  { value: 'evening', label: 'Buổi tối' },
];

export const JOURNAL_ACTIVITY_OPTIONS = [
  { value: '', label: 'Chưa ghi nhận' },
  { value: 'resting', label: 'Đang nghỉ' },
  { value: 'after_activity', label: 'Sau vận động' },
  { value: 'other', label: 'Hoàn cảnh khác' },
];

export function formatShortResultId(id) {
  if (!id) return '—';
  const str = String(id);
  if (!str.startsWith('res_')) return str;
  const suffix = str.slice(4).replace(/[^a-zA-Z0-9]/g, '').slice(-8).toUpperCase();
  if (!suffix) return '—';
  return `KQ-${suffix.length > 4 ? `${suffix.slice(0, -4)}-${suffix.slice(-4)}` : suffix}`;
}

export function toVnDateKey(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  const vn = new Date(d.getTime() + 7 * 3600_000);
  return vn.toISOString().slice(0, 10);
}

// Reuse Intl formatters: constructing two of them for every history point is expensive.
const vnDateFormatter = new Intl.DateTimeFormat('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', day: '2-digit', month: '2-digit', year: '2-digit' });
const vnTimeFormatter = new Intl.DateTimeFormat('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit' });

export function formatVnDateTime(iso) {
  if (!iso) return { date: 'Chưa có thời gian', time: '—' };
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return { date: String(iso), time: '—' };
  const date = vnDateFormatter.format(d);
  const time = vnTimeFormatter.format(d);
  return { date, time };
}

export function getMetricReading(result, key) {
  const digits = key === 'surface_temperature' ? 2 : 1;
  const unit = key === 'bpm' ? 'bpm' : key === 'spo2' ? '%' : '°C';
  const metric = result?.metrics?.[key];

  if (metric?.technical_valid === true && metric.value !== null && metric.value !== undefined) {
    const num = Number(metric.value);
    if (Number.isFinite(num)) {
      return {
        hasValue: true,
        valid: true,
        observedMedian: false,
        count: null,
        value: num,
        formatted: num.toFixed(digits),
        unit,
        noteText: 'Kết quả đã kiểm tra kỹ thuật',
      };
    }
  }

  if (key === 'surface_temperature') {
    const tempObj = result?.quality?.temperature?.object;
    if (tempObj && tempObj.count > 0 && tempObj.value !== null && tempObj.value !== undefined) {
      const median = Number(tempObj.value);
      if (Number.isFinite(median)) {
        return {
          hasValue: true,
          valid: false,
          observedMedian: true,
          count: tempObj.count,
          value: median,
          formatted: median.toFixed(2),
          unit: '°C',
          noteText: `Trung vị ${tempObj.count} lần đọc · Chưa đạt kiểm tra ổn định · Nhiệt độ bề mặt`,
        };
      }
    }
  }

  return {
    hasValue: false,
    valid: false,
    observedMedian: false,
    count: null,
    value: null,
    formatted: '—',
    unit: '',
    noteText: result ? 'Chưa đủ chất lượng hoặc thiếu dữ liệu' : 'Chưa có dữ liệu',
  };
}

export function formatHistoryQualitySummary(result) {
  const labels = [
    ['bpm', 'nhịp mạch'],
    ['spo2', 'SpO₂'],
    ['surface_temperature', 'nhiệt bề mặt'],
  ];
  const missing = labels
    .filter(([key]) => !getMetricReading(result, key).valid)
    .map(([, label]) => label);
  const tempReading = getMetricReading(result, 'surface_temperature');
  const observedTemp = tempReading.observedMedian;
  const missingWithoutTemp = observedTemp ? missing.filter((n) => n !== 'nhiệt bề mặt') : missing;

  if (observedTemp) {
    return [
      missingWithoutTemp.length > 0 ? `Thiếu ${missingWithoutTemp.join(', ')}` : '',
      'Nhiệt độ bề mặt chưa ổn định',
    ]
      .filter(Boolean)
      .join(' · ');
  }
  if (missing.length === 0) return 'Đủ 3 chỉ số';
  if (missing.length === 3) return 'Tín hiệu chưa đạt';
  return `Thiếu ${missing.join(', ')}`;
}

// Use the same display rules as MetricCards, including observed surface medians.
// Select the latest revision before filtering so an older complete revision
// cannot reappear when its replacement has missing measurements.
export function getDisplayableHistoryResults(results = []) {
  return deduplicateHistoryResults(results).filter((result) =>
    ['bpm', 'spo2', 'surface_temperature'].every((key) => getMetricReading(result, key).hasValue),
  );
}

export function canRemeasureResult(result, visit, requests = []) {
  const hasActive = (requests || []).some(
    (r) => r && !['completed', 'failed', 'cancelled', 'rejected', 'expired'].includes(r.state),
  );
  if (hasActive || visit?.active_request_id) return false;
  if (visit?.status === 'needs_remeasure') return true;
  if (result && ['partial', 'quality_failed'].includes(result.outcome)) return true;
  return false;
}

export function selectPreferredResultForVisit(results = [], requestedResultId = '') {
  if (!Array.isArray(results) || results.length === 0) return null;
  if (requestedResultId) {
    const exact = results.find((r) => r && r._id === requestedResultId);
    if (exact) return exact;
  }
  return (
    results.find((r) => r && r.is_current && r.assignment_current && r.selected_for_assessment) ||
    results[0] ||
    null
  );
}

export function deduplicateHistoryResults(results = []) {
  if (!Array.isArray(results) || results.length === 0) return [];
  const byRequest = new Map();
  for (const row of results) {
    if (!row?._id) continue;
    const key = row.request_id || row._id;
    const existing = byRequest.get(key);
    if (!existing || (Number(row.revision) || 0) > (Number(existing.revision) || 0)) {
      byRequest.set(key, row);
    }
  }
  return Array.from(byRequest.values()).sort((a, b) => {
    const ta = new Date(a.computed_at || 0).getTime();
    const tb = new Date(b.computed_at || 0).getTime();
    return tb - ta;
  });
}

export function parseHistoryFilters(searchParams) {
  const rawFrom = searchParams?.get('from') || '';
  const rawTo = searchParams?.get('to') || '';
  const from = /^\d{4}-\d{2}-\d{2}$/.test(rawFrom.trim()) ? rawFrom.trim() : '';
  const to = /^\d{4}-\d{2}-\d{2}$/.test(rawTo.trim()) ? rawTo.trim() : '';
  const pageNum = Number(searchParams?.get('page'));
  const page = Number.isInteger(pageNum) && pageNum > 0 ? pageNum : 1;
  return { from, to, page };
}

export function filterHistoryByVnDateRange(results = [], from = '', to = '') {
  if (!from && !to) return results;
  if (from && to && from > to) return [];
  return results.filter((row) => {
    const day = toVnDateKey(row?.computed_at);
    if (!day) return false;
    if (from && day < from) return false;
    if (to && day > to) return false;
    return true;
  });
}

export function paginateResults(items = [], requestedPage = 1, pageSize = RESULTS_PAGE_SIZE) {
  const total = items.length;
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const page = Math.max(1, Math.min(totalPages, Number(requestedPage) || 1));
  const start = (page - 1) * pageSize;
  return {
    items: items.slice(start, start + pageSize),
    page,
    pageSize,
    total,
    totalPages,
    startIndex: start,
  };
}

export function extractJournalDefaults(visit) {
  const j = visit?.family_journal || {};
  const ans = visit?.answers || {};
  return {
    timeOfDay: j.time_of_day ?? ans.time_of_day?.value ?? '',
    activity: j.activity ?? ans.activity_context?.value ?? '',
    note: j.note ?? ans.self_note?.value ?? '',
  };
}
