import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import HelpPage from '../src/features/help/HelpPage.jsx';
import PrivacyPage from '../src/features/privacy/PrivacyPage.jsx';
import DeletionStatus from '../src/features/privacy/DeletionStatus.jsx';
import { downloadHistory } from '../src/features/privacy/exportHistory.js';

const member = { id: 'pat_a', name: 'Nguyễn Minh An', birth: '1998', shortId: 'HS-AAAA-0001', version: 3 };
function setup(overrides = {}) {
  const api = {
    family: { getHistory: vi.fn(async () => ({ patient_id: member.id, visits: [], results: [] })) },
    privacy: { requestDeletion: vi.fn(async () => ({ patient: { _id: member.id, version: 4 } })), exportHistory: vi.fn(), approveDeletion: vi.fn(async () => ({ job_id: 'del_1', state: 'pending', lifecycle_enabled: false })), getDeletionStatus: vi.fn() },
  };
  const props = { member, members: [member], api, sessionGeneration: 1, siteId: 's1', isAdmin: false, onSaved: vi.fn(), onApproved: vi.fn(), ...overrides };
  const qc = createAppQueryClient();
  const wrap = p => <QueryClientProvider client={qc}><PrivacyPage {...p} /></QueryClientProvider>;
  const view = render(wrap(props));
  return { ...view, api: props.api, props, wrap };
}
afterEach(() => vi.restoreAllMocks());

describe('R20 help, exports and deletion roles', () => {
  it('explains surface temperature, missing values and the measurement posture without diagnosis', () => {
    render(<HelpPage />);
    expect(screen.getByText(/không phải thân nhiệt để kết luận sốt/)).toBeInTheDocument();
    expect(screen.getByText(/không phải 0/)).toBeInTheDocument();
    expect(screen.getByText(/nút rời GPIO33/)).toBeInTheDocument();
  });

  it('requires exact member confirmation for export, preserves notices/limits in the downloaded Blob and rejects foreign payloads', async () => {
    const user = userEvent.setup();
    const { api } = setup();
    const payload = { patient_id: 'pat_a', member: { _id: 'pat_a' }, notice: 'Bản tải về không thu hồi được.', truncated: true, limit_visits: 100, limit_results: 500, results: [] };
    api.privacy.exportHistory.mockResolvedValue({ export: payload });
    const create = vi.fn(() => 'blob:local-export');
    vi.stubGlobal('URL', class extends URL {});
    URL.createObjectURL = create;
    URL.revokeObjectURL = vi.fn();
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    await user.click(screen.getByRole('button', { name: 'Xuất lịch sử JSON' }));
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).getByRole('button', { name: 'Tải JSON về máy' })).toBeDisabled();
    await user.click(within(dialog).getByRole('checkbox'));
    await user.click(within(dialog).getByRole('button', { name: 'Tải JSON về máy' }));
    expect(api.privacy.exportHistory).toHaveBeenCalledWith('pat_a', { confirmedPatientId: 'pat_a' });
    expect(create.mock.calls[0][0]).toBeInstanceOf(Blob);
    expect(click).toHaveBeenCalledOnce();
    expect(screen.getByText(/Bản xuất bị giới hạn/)).toBeInTheDocument();
    expect(() => downloadHistory({ ...payload, patient_id: 'pat_b' }, 'pat_a', member.shortId)).toThrow(/không khớp/);
    vi.unstubAllGlobals();
  });

  it('operator submits one explicit request and sees requested, never deleted or approval controls', async () => {
    const user = userEvent.setup();
    const { api, props } = setup();
    expect(screen.queryByRole('button', { name: 'Phê duyệt xóa hồ sơ (Admin)' })).not.toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Gửi yêu cầu xóa' }));
    await user.click(within(screen.getByRole('dialog')).getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Xác nhận gửi yêu cầu' }));
    expect(await screen.findByText('Đã yêu cầu · Chờ admin')).toBeInTheDocument();
    expect(api.privacy.requestDeletion).toHaveBeenCalledExactlyOnceWith('pat_a', { expectedVersion: 3 });
    expect(props.onSaved).toHaveBeenCalled();
    expect(screen.queryByRole('button', { name: 'Gửi yêu cầu xóa' })).not.toBeInTheDocument();
  });

  it('blocks admin approval for active measurements and confirms patient/version before creating a pending job', async () => {
    const user = userEvent.setup();
    const requested = { ...member, privacyRequest: { state: 'requested' } };
    const { api, props, rerender, wrap } = setup({ member: requested, isAdmin: true });
    const approve = await screen.findByRole('button', { name: 'Phê duyệt xóa hồ sơ (Admin)' });
    await waitFor(() => expect(approve).toBeEnabled());
    await user.click(approve);
    await user.click(within(screen.getByRole('dialog')).getByRole('checkbox'));
    expect(screen.getByRole('button', { name: 'Xác nhận phê duyệt' })).toBeDisabled();
    await user.type(screen.getByLabelText(`Nhập mã ${member.shortId} để phê duyệt`), member.shortId);
    await user.click(screen.getByRole('button', { name: 'Xác nhận phê duyệt' }));
    expect(api.privacy.approveDeletion).toHaveBeenCalledExactlyOnceWith('pat_a', { confirmedPatientId: 'pat_a', expectedVersion: 3 });
    expect(props.onApproved).toHaveBeenCalledWith(expect.objectContaining({ state: 'pending', lifecycle_enabled: false }));
    api.family.getHistory.mockResolvedValue({ visits: [{ active_request_id: 'req_busy' }] });
    rerender(wrap({ ...props, member: { ...requested, id: 'pat_b' } }));
    expect(await screen.findByText(/Đang có yêu cầu đo hoạt động/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Phê duyệt xóa hồ sơ (Admin)' })).toBeDisabled();
  });

  it('shows lifecycle-disabled pending honestly and refreshes job status without approving again', async () => {
    const user = userEvent.setup();
    const api = { privacy: { getDeletionStatus: vi.fn(async () => ({ job: { state: 'pending' }, lifecycle_enabled: false })) } };
    const qc = createAppQueryClient();
    render(<QueryClientProvider client={qc}><DeletionStatus jobId="del_1" api={api} sessionGeneration={1} siteId="s1" /></QueryClientProvider>);
    expect(await screen.findByText('Đang chờ xử lý')).toBeInTheDocument();
    expect(screen.getByText(/Bộ xử lý vòng đời dữ liệu đang tắt/)).toBeInTheDocument();
    api.privacy.getDeletionStatus.mockResolvedValue({ job: { state: 'done' }, lifecycle_enabled: true });
    await user.click(screen.getByRole('button', { name: 'Kiểm tra trạng thái' }));
    expect(await screen.findByText('Đã hoàn tất xử lý')).toBeInTheDocument();
  });

  it('handles 409 with refresh and discards export arriving after switching member', async () => {
    const user = userEvent.setup();
    const { api, props, rerender, wrap } = setup({ onRefreshMember: vi.fn(async () => {}) });
    api.privacy.requestDeletion.mockRejectedValue(Object.assign(new Error('version_conflict'), { status: 409 }));
    await user.click(screen.getByRole('button', { name: 'Gửi yêu cầu xóa' }));
    await user.click(within(screen.getByRole('dialog')).getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Xác nhận gửi yêu cầu' }));
    expect((await screen.findAllByText(/Trạng thái hoặc phiên bản đã thay đổi/)).length).toBeGreaterThan(0);
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Tải lại hồ sơ & trạng thái' }));
    expect(props.onRefreshMember).toHaveBeenCalledWith('pat_a');
    await user.keyboard('{Escape}');
    let resolve;
    api.privacy.exportHistory.mockImplementation(() => new Promise(r => { resolve = r; }));
    await user.click(screen.getByRole('button', { name: 'Xuất lịch sử JSON' }));
    await user.click(within(screen.getByRole('dialog')).getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Tải JSON về máy' }));
    rerender(wrap({ ...props, member: { ...member, id: 'pat_b', name: 'Hồ sơ B' } }));
    await act(async () => resolve({ export: { patient_id: 'pat_a', member: { _id: 'pat_a' } } }));
    expect(screen.getByRole('heading', { name: 'Dữ liệu của Hồ sơ B' })).toBeInTheDocument();
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('integrates admin approval with scoped cache refresh, job URL and F5 restoration without repeating approval', async () => {
    const user = userEvent.setup();
    let approved = false;
    let approvals = 0;
    const fetchImpl = vi.fn(async (url, options = {}) => {
      const payload = url === '/api/bootstrap' ? { login_ready: true }
        : url === '/api/session' ? { csrf: 'csrf_test', context: { role: 'admin', login: 'admin_test', site_id: 's1' } }
        : url === '/api/family' ? { members: approved ? [{ _id: 'pat_b', display_name: 'Hồ sơ B', version: 1 }] : [{ _id: member.id, display_name: member.name, version: 3, family_privacy_request: { state: 'requested' } }] }
        : url === '/api/family/pat_a/history' ? { patient_id: member.id, visits: [], results: [] }
        : url === '/api/deletions/del_test' ? { job: { state: 'pending', patient_id: member.id }, lifecycle_enabled: false }
        : null;
      if (payload) return { ok: true, status: 200, text: async () => JSON.stringify(payload) };
      if (url === '/api/patients/pat_a' && approved) return { ok: false, status: 404, text: async () => JSON.stringify({ error: 'Hồ sơ đang khóa để xử lý' }) };
      if (url === '/api/family/pat_a/approve-deletion') {
        approvals += 1;
        expect(JSON.parse(options.body)).toEqual({ confirmed_patient_id: 'pat_a', expected_version: 3 });
        approved = true;
        return { ok: true, status: 200, text: async () => JSON.stringify({ job_id: 'del_test', state: 'pending', lifecycle_enabled: false }) };
      }
      throw new Error(`Unexpected ${url}`);
    });
    function Location() { return <output data-testid="privacy-url">{useLocation().search}</output>; }
    function mount(path) {
      return render(<AppProviders client={createApiClient({ fetchImpl })} queryClient={createAppQueryClient()} sessionPollIntervalMs={0}><MemoryRouter initialEntries={[path]}><App /><Location /></MemoryRouter></AppProviders>);
    }
    const view = mount('/privacy?member=pat_a');
    const button = await screen.findByRole('button', { name: 'Phê duyệt xóa hồ sơ (Admin)' });
    await waitFor(() => expect(button).toBeEnabled());
    await user.click(button);
    await user.click(within(screen.getByRole('dialog')).getByRole('checkbox'));
    await user.type(screen.getByLabelText(/Nhập mã HS-A để phê duyệt/), 'HS-A');
    await user.click(screen.getByRole('button', { name: 'Xác nhận phê duyệt' }));
    expect(await screen.findByText('Đang chờ xử lý')).toBeInTheDocument();
    expect(screen.getByTestId('privacy-url')).toHaveTextContent('?job=del_test');
    await waitFor(() => expect(screen.getByText('Chưa chọn thành viên gia đình')).toBeInTheDocument());
    expect(fetchImpl.mock.calls.some(([url]) => url === '/api/patients/pat_a')).toBe(false);
    expect(screen.queryByText('Cảnh báo kết nối')).not.toBeInTheDocument();
    view.unmount();
    mount('/privacy?job=del_test');
    expect(await screen.findByText('Đang chờ xử lý')).toBeInTheDocument();
    expect(screen.getByText('Chưa chọn thành viên gia đình')).toBeInTheDocument();
    expect(screen.queryByText(/Hồ sơ đang xem: Hồ sơ B/)).not.toBeInTheDocument();
    expect(approvals).toBe(1);
  });
});
