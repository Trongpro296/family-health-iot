import { describe, expect, it, vi } from 'vitest';
import { act, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useNavigate } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createIntentStore } from '../src/api/idempotency.js';
import IntakeEditor from '../src/features/tracking/IntakeEditor.jsx';

const A = 'pat_aaaaaaaaaaaaaaaaaaaaaaaaaaaa1111';
const B = 'pat_bbbbbbbbbbbbbbbbbbbbbbbbbbbb2222';
const outside = 'pat_cccccccccccccccccccccccccccc3333';
const members = [A, B].map((id, index) => ({ _id: id, display_name: 'Nguyễn Minh An', version: 1, birth: { precision: 'year', value: String(1985 + index) }, consent: { granted: true } }));
const reply = (data, status = 200) => ({ ok: status < 400, status, text: async () => JSON.stringify(data) });

function mount(path, extra) {
  const calls = [];
  const fetchImpl = vi.fn(async (url, options = {}) => {
    calls.push({ url, method: options.method });
    if (extra) { const value = await extra(url, options); if (value) return value; }
    if (url === '/api/bootstrap') return reply({ login_ready: false });
    if (url === '/api/session') return reply({ demo: true, csrf: 'r16', context: { site_id: 'site_r16', role: 'operator' } });
    if (url === '/api/family') return reply({ members });
    if (url.startsWith('/api/patients?')) return reply({ patients: [] });
    if (url === `/api/patients/${outside}`) return reply({ patient: { ...members[0], _id: outside, display_name: 'Hồ sơ ngoài trang tổng quan' } });
    if (url.startsWith('/api/patients/')) return reply({ error: 'Không tìm thấy hồ sơ' }, 404);
    if (url.includes('/history')) return reply({ patient_id: url.split('/')[3], results: [], visits: [] });
    if (url.startsWith('/api/visits?')) return reply({ visits: [] });
    if (url.startsWith('/api/questionnaire')) return reply({ questionnaire: { questions: [], sections: [] } });
    if (url === '/api/devices') return reply({ devices: [] });
    throw new Error(`Unexpected ${url}`);
  });
  function BackForward() { const nav = useNavigate(); return <><button onClick={() => nav(-1)}>Back test</button><button onClick={() => nav(1)}>Forward test</button></>; }
  render(<MemoryRouter initialEntries={[path]}><AppProviders client={createApiClient({ fetchImpl })} sessionPollIntervalMs={0}><App /><BackForward /></AppProviders></MemoryRouter>);
  return calls;
}

describe('R16 exact member scope at route/search boundaries', () => {
  it('preserves a dirty intake and refuses to overwrite a newly observed version', async () => {
    const user = userEvent.setup();
    const updateVisit = vi.fn();
    const visit = { _id: 'asm_a', version: 1, status: 'draft', reason: 'Theo dõi', notes: '', answers: {} };
    const props = { member: { id: A, name: 'An', shortId: 'HS-AAAA-1111' }, visit, evaluation: {}, questionnaire: { questions: [], sections: [] }, api: { tracking: { updateVisit } }, intents: createIntentStore(), onReloadVisit: vi.fn().mockRejectedValue(new Error('Mạng tạm ngắt')) };
    const view = render(<IntakeEditor {...props} />);
    const notes = screen.getByLabelText(/Ghi chú thêm/);
    await user.type(notes, 'Nội dung đang nhập');
    view.rerender(<IntakeEditor {...props} visit={{ ...visit, version: 2, notes: 'Bản khác' }} />);
    expect(notes).toHaveValue('Nội dung đang nhập');
    expect(notes).toHaveFocus();
    await user.click(screen.getByRole('button', { name: 'Lưu nháp', exact: true }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Lượt theo dõi đã có bản cập nhật mới');
    expect(notes).toHaveValue('Nội dung đang nhập');
    expect(updateVisit).not.toHaveBeenCalled();
    await user.click(screen.getByRole('button', { name: 'Tải lại nháp mới nhất' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Mạng tạm ngắt');
    expect(notes).toHaveValue('Nội dung đang nhập');
  });

  it('does not fall back to A for an unknown deep-link member or request A history', async () => {
    const calls = mount('/members/pat_missing/history');
    await screen.findByText('Không tìm thấy hồ sơ');
    expect(screen.queryByRole('heading', { name: 'Lịch sử kết quả & theo dõi' })).not.toBeInTheDocument();
    expect(calls.some(call => call.url === `/api/family/${A}/history`)).toBe(false);
    expect(screen.getAllByText('Chưa chọn thành viên gia đình').length).toBeGreaterThan(0);
  });

  it('resolves an exact authorized member outside the overview limit without substituting A', async () => {
    const calls = mount(`/members/${outside}/history`);
    await screen.findByRole('heading', { name: 'Lịch sử kết quả & theo dõi' });
    expect(screen.getByLabelText('Thành viên lịch sử')).toHaveValue(outside);
    expect(calls.some(call => call.url === `/api/family/${outside}/history`)).toBe(true);
    expect(calls.some(call => call.url === `/api/family/${A}/history`)).toBe(false);
  });

  it('keeps the selected member when a search returns no rows and navigation uses the full roster', async () => {
    const user = userEvent.setup();
    const calls = mount('/members');
    await screen.findByRole('heading', { name: /Danh sách thành viên/ });
    await user.type(screen.getByLabelText('Tìm thành viên'), 'Không có tên này');
    await user.click(screen.getByRole('button', { name: 'Tìm', exact: true }));
    await waitFor(() => expect(calls.some(call => call.url.startsWith('/api/patients?'))).toBe(true));
    expect(within(screen.getByLabelText('Chi tiết hồ sơ đang chọn')).getByRole('heading', { name: 'Nguyễn Minh An' })).toBeInTheDocument();
    await user.click(within(screen.getByRole('navigation', { name: 'Điều hướng chính' })).getByRole('button', { name: 'Lần theo dõi', exact: true }));
    const select = await screen.findByLabelText('Thành viên áp dụng');
    expect(select).toHaveValue(A);
    expect(within(select).getAllByRole('option')).toHaveLength(2);
  });

  it('Back and Forward select route IDs immediately without showing another member history', async () => {
    const user = userEvent.setup();
    mount(`/members/${A}/history`);
    const select = await screen.findByLabelText('Thành viên lịch sử');
    await user.selectOptions(select, B);
    await waitFor(() => expect(screen.getByLabelText('Thành viên lịch sử')).toHaveValue(B));
    // A route replacement is intentional for member switching. Add a separate history entry via menu.
    await user.click(within(screen.getByRole('navigation', { name: 'Điều hướng chính' })).getByRole('button', { name: 'Hiểu kết quả', exact: true }));
    await screen.findByRole('heading', { name: 'Hiểu đúng kết quả theo dõi' });
    await user.click(screen.getByRole('button', { name: 'Back test' }));
    await waitFor(() => expect(screen.getByLabelText('Thành viên lịch sử')).toHaveValue(B));
    await user.click(screen.getByRole('button', { name: 'Forward test' }));
    await screen.findByRole('heading', { name: 'Hiểu đúng kết quả theo dõi' });
    await act(async () => {});
  });
});
