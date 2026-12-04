import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClientProvider } from '@tanstack/react-query';
import { createAppQueryClient } from '../src/app/queryClient.js';
import { createIntentStore } from '../src/api/idempotency.js';
import TelegramConnection from '../src/features/members/TelegramConnection.jsx';
import MemberFormDialog from '../src/features/members/MemberFormDialog.jsx';

const member = { id: 'pat_new', name: 'Nam', consent_granted: true };
const status = { configured: true, state: 'unlinked', listener_online: true, demo: false, connection_version: '' };
const pending = { ...status, state: 'pending', connection_version: 'version-a', url: 'https://t.me/antam_family_bot?start=' + 'a'.repeat(32), qr: { size: 29, path: 'M1,1h1v1h-1z' }, expires_at: Date.now() / 1000 + 900 };

function setup() {
  let current = status;
  const api = { family: {
    getTelegramStatus: vi.fn(async () => ({ telegram: current })),
    createTelegramLink: vi.fn(async () => { current = pending; return { telegram: current }; }),
    testTelegram: vi.fn(async () => ({ telegram: current })),
    unlinkTelegram: vi.fn(async () => { current = status; return { telegram: current }; }),
  }, members: {
    createMember: vi.fn(async () => ({ patient: { _id: member.id, display_name: member.name, version: 1, consent: { granted: true } } })),
  } };
  return { api, setStatus: (next) => { current = next; } };
}

function wrap(node) { return <QueryClientProvider client={createAppQueryClient()}>{node}</QueryClientProvider>; }

describe('Telegram connection in member profiles', () => {
  it('creates only on click, updates confirmed state, sends test, and confirms scoped unlink', async () => {
    const user = userEvent.setup();
    const { api, setStatus } = setup();
    render(wrap(<TelegramConnection member={member} api={api} />));
    await screen.findByText('Chưa kết nối');
    expect(api.family.createTelegramLink).not.toHaveBeenCalled();
    await user.click(screen.getByRole('button', { name: 'Kết nối Telegram' }));
    const dialog = await screen.findByRole('dialog', { name: 'Kết nối Telegram cho Nam' });
    expect(within(dialog).getByRole('img', { name: 'QR kết nối Telegram cho Nam' })).toBeInTheDocument();
    expect(within(dialog).getByRole('link', { name: 'Mở Telegram' })).toHaveAttribute('href', pending.url);
    expect(api.family.createTelegramLink).toHaveBeenCalledExactlyOnceWith(member.id);
    await user.click(within(dialog).getAllByRole('button', { name: 'Đóng', exact: true })[0]);
    setStatus({ ...status, state: 'linked', connection_version: 'version-a', recipient_label: '@nam' });
    await user.click(screen.getByRole('button', { name: 'Kiểm tra lại' }));
    await screen.findByText('@nam');
    await user.click(screen.getByRole('button', { name: 'Gửi thử' }));
    expect(api.family.testTelegram).toHaveBeenCalledWith(member.id, 'version-a');
    await user.click(screen.getByRole('button', { name: 'Ngắt kết nối' }));
    expect(api.family.unlinkTelegram).not.toHaveBeenCalled();
    await user.click(screen.getByRole('button', { name: 'Xác nhận ngắt kết nối' }));
    await screen.findByText('Chưa kết nối');
    expect(api.family.unlinkTelegram).toHaveBeenCalledWith(member.id, 'version-a');
  });

  it('creates the profile first then opens QR within the same creation dialog when opted in', async () => {
    const user = userEvent.setup();
    const { api } = setup();
    const saved = vi.fn();
    const close = vi.fn();
    render(wrap(<MemberFormDialog open api={api} intents={createIntentStore()} onSaved={saved} onClose={close} />));
    await user.type(screen.getByLabelText('Họ và tên thành viên'), 'Nam');
    await user.click(screen.getByRole('checkbox', { name: 'Kết nối Telegram sau khi tạo hồ sơ' }));
    await user.click(screen.getByRole('button', { name: 'Tạo hồ sơ thành viên' }));
    await screen.findByRole('img', { name: 'QR kết nối Telegram cho Nam' });
    expect(screen.getAllByRole('dialog')).toHaveLength(1);
    expect(api.members.createMember).toHaveBeenCalledTimes(1);
    expect(api.family.createTelegramLink).toHaveBeenCalledWith('pat_new');
    expect(api.members.createMember.mock.invocationCallOrder[0]).toBeLessThan(api.family.createTelegramLink.mock.invocationCallOrder[0]);
    expect(saved).toHaveBeenCalled();
    expect(close).not.toHaveBeenCalled();
    await user.click(screen.getByRole('button', { name: 'Hoàn tất' }));
    expect(close).toHaveBeenCalledTimes(1);
  });

  it('keeps a saved profile when link creation fails and retry does not create another profile', async () => {
    const user = userEvent.setup();
    const { api } = setup();
    api.family.createTelegramLink.mockRejectedValueOnce(new Error('Telegram tạm gián đoạn'));
    render(wrap(<MemberFormDialog open api={api} intents={createIntentStore()} onSaved={vi.fn()} />));
    await user.type(screen.getByLabelText('Họ và tên thành viên'), 'Nam');
    await user.click(screen.getByRole('checkbox', { name: 'Kết nối Telegram sau khi tạo hồ sơ' }));
    await user.click(screen.getByRole('button', { name: 'Tạo hồ sơ thành viên' }));
    await screen.findByText('Telegram tạm gián đoạn');
    await user.click(await screen.findByRole('button', { name: 'Kết nối Telegram' }));
    await screen.findByRole('img', { name: 'QR kết nối Telegram cho Nam' });
    expect(api.members.createMember).toHaveBeenCalledTimes(1);
    expect(api.family.createTelegramLink).toHaveBeenCalledTimes(2);
  });

  it('does not create a Telegram link when the optional checkbox is off', async () => {
    const user = userEvent.setup();
    const { api } = setup();
    const close = vi.fn();
    render(wrap(<MemberFormDialog open api={api} intents={createIntentStore()} onSaved={vi.fn()} onClose={close} />));
    await user.type(screen.getByLabelText('Họ và tên thành viên'), 'Nam');
    await user.click(screen.getByRole('button', { name: 'Tạo hồ sơ thành viên' }));
    await waitFor(() => expect(close).toHaveBeenCalled());
    expect(api.family.createTelegramLink).not.toHaveBeenCalled();
  });
});
