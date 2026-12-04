export const PORTAL_ROUTE_SPECS = [
  { key: 'overview', path: '/', label: 'Tổng quan (mặc định)' },
  { key: 'overview', path: '/overview', label: 'Tổng quan gia đình' },
  { key: 'login', path: '/login', label: 'Đăng nhập & mở phiên' },
  { key: 'members', path: '/members', label: 'Thành viên gia đình' },
  { key: 'tracking', path: '/tracking', label: 'Lần theo dõi (chưa chọn thành viên)' },
  { key: 'tracking', path: '/members/:memberId/tracking', label: 'Lần theo dõi theo thành viên' },
  { key: 'tracking', path: '/members/:memberId/tracking/:visitId', label: 'Chi tiết phiên theo dõi' },
  { key: 'history', path: '/history', label: 'Lịch sử (chưa chọn thành viên)' },
  { key: 'history', path: '/members/:memberId/history', label: 'Lịch sử toàn thành viên' },
  { key: 'history', path: '/members/:memberId/history/:resultId', label: 'Chi tiết kết quả & waveform' },
  { key: 'devices', path: '/devices', label: 'Thiết bị theo không gian' },
  { key: 'reminders', path: '/reminders', label: 'Lịch nhắc (chưa chọn thành viên)' },
  { key: 'reminders', path: '/members/:memberId/reminders', label: 'Lịch nhắc theo thành viên' },
  { key: 'help', path: '/help', label: 'Hiểu đúng các chỉ số' },
  { key: 'privacy', path: '/privacy', label: 'Quyền, xuất dữ liệu & yêu cầu xóa' },
  { key: 'components', path: '/components', label: 'Trang component mẫu (R06)' },
];

export function extractMemberIdFromPath(pathname = '') {
  const match = pathname.match(/^\/members\/([^/]+)\/(?:tracking|history|reminders)(?:\/|$)/);
  if (match && match[1]) {
    try {
      return decodeURIComponent(match[1]);
    } catch {
      return match[1];
    }
  }
  return '';
}

export function extractVisitIdFromPath(pathname = '') {
  const match = pathname.match(/^\/members\/[^/]+\/tracking\/([^/]+)(?:\/|$)/);
  if (match && match[1]) {
    try {
      return decodeURIComponent(match[1]);
    } catch {
      return match[1];
    }
  }
  return '';
}

export function extractResultIdFromPath(pathname = '') {
  const match = pathname.match(/^\/members\/[^/]+\/history\/([^/]+)(?:\/|$)/);
  if (match && match[1]) {
    try {
      return decodeURIComponent(match[1]);
    } catch {
      return match[1];
    }
  }
  return '';
}
