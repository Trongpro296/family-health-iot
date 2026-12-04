export const NAVIGATION_ITEMS = [
  { key: 'overview', label: 'Tổng quan', icon: 'grid', path: '/overview' },
  { key: 'members', label: 'Thành viên', icon: 'users', path: '/members' },
  { key: 'tracking', label: 'Lần theo dõi', icon: 'pulse', path: '/tracking' },
  { key: 'history', label: 'Kết quả & lịch sử', icon: 'file', path: '/history' },
  { key: 'devices', label: 'Thiết bị', icon: 'device', path: '/devices' },
  { key: 'reminders', label: 'Lịch nhắc đo', icon: 'clock', path: '/reminders' },
  { key: 'help', label: 'Hiểu kết quả', icon: 'book', path: '/help' },
  { key: 'privacy', label: 'Dữ liệu & quyền', icon: 'shield', path: '/privacy' },
];

export const ROUTE_TITLES = {
  overview: 'Tổng quan',
  members: 'Thành viên',
  tracking: 'Lần theo dõi',
  history: 'Kết quả & lịch sử',
  devices: 'Thiết bị',
  reminders: 'Lịch nhắc đo',
  help: 'Hiểu kết quả',
  privacy: 'Dữ liệu & quyền',
  login: 'Đăng nhập & phiên',
  components: 'Component mẫu',
};

export function buildSectionPath(sectionKey, memberId = '') {
  const safeId = memberId ? encodeURIComponent(memberId) : '';
  switch (sectionKey) {
    case 'overview':
      return '/overview';
    case 'members':
      return '/members';
    case 'tracking':
      return safeId ? `/members/${safeId}/tracking` : '/tracking';
    case 'history':
      return safeId ? `/members/${safeId}/history` : '/history';
    case 'devices':
      return '/devices';
    case 'reminders':
      return safeId ? `/members/${safeId}/reminders` : '/reminders';
    case 'help':
      return '/help';
    case 'privacy':
      return safeId ? `/privacy?member=${safeId}` : '/privacy';
    case 'components':
      return '/components';
    case 'login':
      return '/login';
    default:
      return '/overview';
  }
}

export function getSectionFromPathname(pathname = '/') {
  const clean = (pathname || '/').replace(/\/+$/, '') || '/';
  if (clean === '/' || clean === '/overview') return 'overview';
  if (clean === '/members') return 'members';
  if (clean === '/devices') return 'devices';
  if (clean === '/help') return 'help';
  if (clean === '/privacy') return 'privacy';
  if (clean === '/login') return 'login';
  if (clean === '/components') return 'components';
  if (clean === '/tracking' || /^\/members\/[^/]+\/tracking(\/[^/]+)?$/.test(clean)) {
    return 'tracking';
  }
  if (clean === '/history' || /^\/members\/[^/]+\/history(\/[^/]+)?$/.test(clean)) {
    return 'history';
  }
  if (clean === '/reminders' || /^\/members\/[^/]+\/reminders$/.test(clean)) {
    return 'reminders';
  }
  return 'overview';
}
