import { TERMINAL_MEASUREMENT_STATES } from '../../api/index.js';

export const PENDING_PROBE_STATES = new Set(['pending', 'retry', 'inflight']);

export const DEVICE_REASON_LABELS = {
  device_disabled: 'Thiết bị đang tắt',
  wrong_mode: 'Thiết bị chưa ở chế độ đo gia đình',
  unsupported_protocol: 'Sai phiên bản giao thức',
  clock_untrusted: 'Thiết bị chưa đồng bộ giờ chuẩn',
  never_observed: 'Chưa có phản hồi kiểm tra từ thiết bị',
  observation_stale: 'Cần kiểm tra lại kết nối thiết bị',
  device_busy: 'Thiết bị đang phục vụ một lượt đo khác',
  device_reconciling: 'Thiết bị đang đối soát trạng thái cũ',
  fence_exhausted: 'Cần đặt lại bộ đếm phiên thiết bị',
};

export const REQUEST_STATE_LABELS = {
  created: 'Đang tạo yêu cầu',
  dispatched: 'Đang gửi lệnh tới thiết bị (chờ thiết bị nhận)',
  accepted: 'Thiết bị đã nhận lệnh',
  waiting_confirmation: 'Chờ bấm nút đo rời',
  waiting_contact: 'Đang kiểm tra tiếp xúc; giữ yên tay',
  acquiring: 'Đang thu tín hiệu (~15 giây)',
  uploading: 'Đang gửi dữ liệu thô (chưa phải kết quả)',
  analyzing: 'Đang kiểm tra và tính kết quả',
  completed: 'Đã hoàn tất xử lý',
  reconciling: 'Đang đối soát trạng thái thiết bị',
  cancelled: 'Đã xác nhận hủy',
  expired: 'Hết hạn chờ phản hồi',
  failed: 'Đo thất bại',
  rejected: 'Thiết bị từ chối lệnh',
};

export const REQUEST_STATE_TONES = {
  created: 'info',
  dispatched: 'info',
  accepted: 'info',
  waiting_confirmation: 'info',
  waiting_contact: 'info',
  acquiring: 'info',
  uploading: 'info',
  analyzing: 'info',
  reconciling: 'warning',
  completed: 'techOk',
  cancelled: 'neutral',
  expired: 'warning',
  failed: 'warning',
  rejected: 'warning',
};

export const ERROR_REASON_LABELS = {
  none: '',
  busy: 'Thiết bị đang bận lượt khác',
  boot_mismatch: 'Thiết bị vừa khởi động lại, cần kiểm tra lại kết nối',
  clock_untrusted: 'Đồng hồ thiết bị chưa đồng bộ',
  expired: 'Lệnh đã quá hạn 30 giây',
  stale_fence: 'Mã phiên lệnh đã cũ, cần kiểm tra lại thiết bị',
  identity_conflict: 'Không khớp định danh thiết bị/phiên đo',
  confirmation_timeout: 'Quá thời gian chờ bấm nút xác nhận trên thiết bị',
  contact_timeout: 'Chưa nhận đủ tiếp xúc ngón tay trong 60 giây',
  cancelled_by_operator: 'Đã hủy theo yêu cầu từ gia đình',
  cancelled_on_device: 'Đã hủy trực tiếp trên thiết bị',
  storage_error: 'Lỗi bộ nhớ tạm trên thiết bị',
  sensor_error: 'Lỗi cảm biến trên thiết bị',
  interrupted: 'Lượt đo bị gián đoạn trước khi hoàn tất',
  unknown_request: 'Thiết bị không tìm thấy yêu cầu tương ứng',
  not_ready: 'Thiết bị chưa ở trạng thái sẵn sàng',
  bad_payload: 'Gói điều khiển không hợp lệ',
  raw_mismatch: 'Dữ liệu thô không khớp chữ ký kiểm tra',
  not_started: 'Thiết bị chưa bắt đầu lượt đo này',
  authorization_or_device_changed: 'Quyền hồ sơ hoặc trạng thái thiết bị đã thay đổi',
};

export const OUTCOME_LABELS = {
  usable: 'Đủ 3 chỉ số',
  partial: 'Đủ một phần chỉ số',
  quality_failed: 'Tín hiệu chưa đạt · Cần đo lại',
  cancelled: 'Đã hủy',
  out_of_scope: 'Ngoài phạm vi',
};

export const PROGRESS_PHASES = [
  { key: 'accepted', label: 'Thiết bị nhận lệnh' },
  { key: 'waiting_confirmation', label: 'Bấm nút đo' },
  { key: 'waiting_contact', label: 'Kiểm tra tiếp xúc' },
  { key: 'acquiring', label: 'Thu mẫu (~15s)' },
  { key: 'uploading', label: 'Gửi dữ liệu thô' },
  { key: 'analyzing', label: 'Đối soát & lưu' },
];

const COACH_PHASE_COPY = {
  created: {
    phaseTag: 'Khởi tạo yêu cầu',
    title: 'Đang chuẩn bị yêu cầu gửi tới ESP32',
    description: 'Giữ thiết bị có nguồn và kết nối mạng. Không cần bấm nút lặp lại.',
    handSafeToLift: false,
    tone: 'info',
  },
  dispatched: {
    phaseTag: 'Chờ thiết bị xác nhận',
    title: 'Đang gửi lệnh tới thiết bị',
    description: 'Giữ nguồn và mạng. Chờ thiết bị nhận lệnh.',
    handSafeToLift: false,
    tone: 'info',
  },
  accepted: {
    phaseTag: 'Chuẩn bị tư thế',
    title: 'Thiết bị đã nhận yêu cầu — chuẩn bị cố định tay',
    description: 'Đặt thiết bị chắc trên mặt phẳng, chuẩn bị đặt ngón tay lên MAX30102 và cảm biến nhiệt hướng vào da.',
    handSafeToLift: false,
    tone: 'info',
  },
  waiting_confirmation: {
    phaseTag: 'Cố định tay & bấm nút đo',
    title: 'Cố định tay, rồi bấm nút đo rời',
    description: 'Giữ tay trên cảm biến. Khi đèn xanh dương nháy kép, bấm ngắn nút đo rời bằng tay còn lại.',
    handSafeToLift: false,
    tone: 'info',
  },
  waiting_contact: {
    phaseTag: 'Kiểm tra tiếp xúc',
    title: 'Giữ yên tay để kiểm tra tiếp xúc',
    description: 'Không nhấc ngón tay. Thiết bị kiểm tra độ ổn định tiếp xúc (khoảng 1 giây) trước khi thu mẫu.',
    handSafeToLift: false,
    tone: 'info',
  },
  acquiring: {
    phaseTag: 'Đang thu mẫu (~15 giây)',
    title: 'Giữ nguyên tư thế — thiết bị đang thu tín hiệu',
    description: 'Giữ yên khoảng 15 giây, đến khi có tín hiệu báo thu xong.',
    handSafeToLift: false,
    tone: 'info',
  },
  uploading: {
    phaseTag: 'Gửi dữ liệu',
    title: 'Đã thu xong — có thể nhấc tay khỏi cảm biến',
    description: 'Giữ nguồn và mạng đến khi lưu xong.',
    handSafeToLift: true,
    tone: 'info',
  },
  analyzing: {
    phaseTag: 'Chờ lưu & phân tích',
    title: 'Đang kiểm tra và tính kết quả',
    description: 'Chờ kiểm tra chất lượng và lưu kết quả.',
    handSafeToLift: true,
    tone: 'info',
  },
  reconciling: {
    phaseTag: 'Đang đối soát trạng thái',
    title: 'Đang xác minh trạng thái cuối trên ESP32',
    description: 'Không tạo yêu cầu đo mới hoặc ngắt nguồn thiết bị khi trạng thái hủy/đo chưa được ESP32 xác nhận.',
    handSafeToLift: false,
    tone: 'warning',
  },
};

export function formatShortRequestId(id) {
  if (!id) return '—';
  const str = String(id);
  if (!str.startsWith('req_')) return str;
  const suffix = str.slice(4).replace(/[^a-zA-Z0-9]/g, '').slice(-8).toUpperCase();
  if (!suffix) return '—';
  return `YC-${suffix.length > 4 ? `${suffix.slice(0, -4)}-${suffix.slice(-4)}` : suffix}`;
}

export function isPendingProbe(device) {
  return Boolean(device?.pending_query && PENDING_PROBE_STATES.has(device.pending_query.state));
}

export function hasAnyPendingProbe(devices = []) {
  return (devices || []).some(isPendingProbe);
}

export function getActiveMeasurementRequest(requests = []) {
  return (requests || []).find((r) => r && !TERMINAL_MEASUREMENT_STATES.has(r.state)) || null;
}

export function getLatestCurrentResult(results = []) {
  if (!Array.isArray(results) || results.length === 0) return null;
  return (
    results.find((r) => r && r.is_current && r.assignment_current && r.selected_for_assessment) ||
    results[0] ||
    null
  );
}

export function canCreateMeasurementForVisit(visit, requests = [], results = []) {
  if (!visit) return false;
  if (getActiveMeasurementRequest(requests)) return false;
  const latestRes = getLatestCurrentResult(results);
  if (visit.status === 'submitted' || visit.status === 'needs_remeasure') return true;
  if (
    visit.status === 'completed' &&
    latestRes &&
    ['partial', 'quality_failed'].includes(latestRes.outcome)
  ) {
    return true;
  }
  return false;
}

export function canCancelMeasurementRequest(request) {
  if (!request) return false;
  if (request.cancel_requested) return false;
  return !TERMINAL_MEASUREMENT_STATES.has(request.state);
}

export function computeProgressSteps(request) {
  const order = PROGRESS_PHASES.map((p) => p.key);
  const state = request?.state || 'created';
  const isTerminal = TERMINAL_MEASUREMENT_STATES.has(state);
  const idx = order.indexOf(state);

  return PROGRESS_PHASES.map((phase, i) => {
    let status = 'todo';
    if (state === 'completed') {
      status = 'done';
    } else if (isTerminal) {
      status = i < Math.max(idx, 0) ? 'done' : 'stopped';
    } else if (state === 'reconciling') {
      const devIdx = request?.device_state ? order.indexOf(request.device_state) : -1;
      status = devIdx >= i ? 'done' : 'pending';
    } else if (i < idx) {
      status = 'done';
    } else if (i === idx) {
      status = 'active';
    }
    return { ...phase, index: i + 1, status };
  });
}

export function getCoachContent(request, member) {
  const memberLabel = member?.name || 'Thành viên';
  const state = request?.state || 'created';
  if (COACH_PHASE_COPY[state]) {
    return {
      eyebrow: `ĐANG ĐO CHO ${memberLabel.toUpperCase()}`,
      ...COACH_PHASE_COPY[state],
      phaseTag: PROGRESS_PHASES.some((phase) => phase.key === state)
        ? `Pha ${PROGRESS_PHASES.findIndex((phase) => phase.key === state) + 1} · ${COACH_PHASE_COPY[state].phaseTag}`
        : COACH_PHASE_COPY[state].phaseTag,
    };
  }
  if (state === 'completed') {
    return {
      eyebrow: `HOÀN TẤT ĐO CHO ${memberLabel.toUpperCase()}`,
      phaseTag: 'Đã hoàn tất xử lý',
      title: 'Đã lưu kết quả đo',
      description: 'Bạn có thể nhấc tay khỏi thiết bị. Kết quả đã được kiểm tra và lưu vào lượt theo dõi.',
      handSafeToLift: true,
      tone: 'techOk',
    };
  }
  const reasonText =
    (request?.device_reason && request.device_reason !== 'none'
      ? ERROR_REASON_LABELS[request.device_reason] || request.device_reason
      : '') ||
    (request?.outcome ? ERROR_REASON_LABELS[request.outcome] || request.outcome : '');

  return {
    eyebrow: `LƯỢT ĐO CHO ${memberLabel.toUpperCase()}`,
    phaseTag: REQUEST_STATE_LABELS[state] || state,
    title: state === 'cancelled' ? 'Đã xác nhận hủy yêu cầu đo' : 'Lần đo đã dừng trước khi hoàn tất',
    description:
      reasonText ||
      (state === 'cancelled'
        ? 'Thiết bị đã xác nhận hủy yêu cầu này. Bạn có thể đo lại hoặc tạo lượt mới.'
        : 'Bạn có thể kiểm tra lại thiết bị và bắt đầu phiên đo mới nếu cần.'),
    handSafeToLift: true,
    tone: state === 'cancelled' ? 'neutral' : 'warning',
  };
}

export function formatReadinessSummary(device) {
  if (!device) {
    return {
      ready: false,
      label: 'Chưa chọn thiết bị',
      tone: 'neutral',
      reasonsText: '',
      stale: true,
    };
  }
  const reasons = (device.readiness_reasons || []).map(
    (r) => DEVICE_REASON_LABELS[r] || r,
  );
  const stale =
    Boolean(device.stale) ||
    (device.readiness_reasons || []).includes('observation_stale') ||
    (typeof device.age_seconds === 'number' && device.age_seconds > 15);
  return {
    ready: Boolean(device.ready_for_request),
    label: device.ready_for_request
      ? 'Sẵn sàng nhận lệnh'
      : device.busy
        ? 'Thiết bị đang bận / đối soát'
        : 'Chưa sẵn sàng',
    tone: device.ready_for_request ? 'techOk' : device.busy ? 'warning' : 'neutral',
    reasonsText: reasons.join(' · '),
    stale,
  };
}

export function formatTimestampVn(iso) {
  if (!iso) return 'Chưa rõ';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleString('vi-VN', {
    timeZone: 'Asia/Ho_Chi_Minh',
    dateStyle: 'short',
    timeStyle: 'medium',
  });
}
