import { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Dialog from '../src/components/ui/Dialog.jsx';
import AppShell from '../src/components/layout/AppShell.jsx';
import TrendChart from '../src/features/charts/TrendChart.jsx';
import MeasurementCoach from '../src/features/measurements/MeasurementCoach.jsx';

describe('R14 keyboard and focus regression', () => {
  it('isolates background, skips hidden/closed details, wraps both directions and restores scroll/focus', async () => {
    const user = userEvent.setup();
    function Example() {
      const [open, setOpen] = useState(false);
      return <><button onClick={() => setOpen(true)}>Mở</button><Dialog open={open} title="Xác nhận" onClose={() => setOpen(false)}>
        <details><summary>Thêm thông tin</summary><button>Ẩn trong details</button></details>
        <div hidden><button>Ẩn hoàn toàn</button></div><button>Cuối</button>
      </Dialog></>;
    }
    const overflow = document.body.style.overflow;
    render(<Example />);
    const trigger = screen.getByRole('button', { name: 'Mở' });
    await user.click(trigger);
    expect(trigger).toHaveAttribute('inert');
    expect(document.body.style.overflow).toBe('hidden');
    expect(screen.getByRole('button', { name: 'Đóng' })).toHaveFocus();
    await user.tab({ shift: true });
    expect(screen.getByRole('button', { name: 'Cuối' })).toHaveFocus();
    await user.tab();
    await user.tab();
    expect(screen.getByText('Thêm thông tin')).toHaveFocus();
    await user.tab();
    expect(screen.getByRole('button', { name: 'Cuối' })).toHaveFocus();
    await user.keyboard('{Escape}');
    expect(trigger).not.toHaveAttribute('inert');
    expect(trigger).toHaveFocus();
    expect(document.body.style.overflow).toBe(overflow);
  });

  it('traps mobile drawer, includes logout and returns focus on Escape; section change focuses heading only once', async () => {
    const user = userEvent.setup();
    const onNavigate = vi.fn();
    const { rerender } = render(<AppShell activeSection="overview" isAuthenticated onNavigate={onNavigate}><input aria-label="Ghi chú" /></AppShell>);
    await user.click(screen.getByRole('button', { name: 'Mở menu' }));
    const drawer = screen.getByRole('dialog');
    expect(within(drawer).getByRole('navigation')).toBeInTheDocument();
    expect(within(drawer).getByRole('button', { name: 'Đóng menu ×' })).toHaveFocus();
    await user.tab({ shift: true });
    expect(within(drawer).getByRole('button', { name: 'Đăng xuất' })).toHaveFocus();
    await user.tab();
    expect(within(drawer).getByRole('button', { name: 'Đóng menu ×' })).toHaveFocus();
    await user.keyboard('{Escape}');
    expect(screen.getByRole('button', { name: 'Mở menu' })).toHaveFocus();
    rerender(<AppShell activeSection="members" isAuthenticated><input aria-label="Ghi chú" /></AppShell>);
    expect(screen.getByRole('heading', { level: 1 })).toHaveFocus();
    screen.getByLabelText('Ghi chú').focus();
    rerender(<AppShell activeSection="members" isAuthenticated notice="Đã tải lại"><input aria-label="Ghi chú" /></AppShell>);
    expect(screen.getByLabelText('Ghi chú')).toHaveFocus();
  });

  it('closes the mobile drawer before logout and restores the background', async () => {
    const user = userEvent.setup();
    const logout = vi.fn();
    render(<AppShell isAuthenticated onLogout={logout}><p>Nội dung</p></AppShell>);
    await user.click(screen.getByRole('button', { name: 'Mở menu' }));
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Đăng xuất' }));
    expect(logout).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(document.querySelector('main')).not.toHaveAttribute('inert');
  });

  it('uses roving tabs with arrows/Home/End and a native selector to read chart points', async () => {
    const user = userEvent.setup();
    const results = [1, 2].map(n => ({ _id: `res_${n}`, request_id: `req_${n}`, revision: 1, computed_at: `2026-12-03T0${n}:00:00Z`, metrics: { bpm: { value: 70 + n, technical_valid: true }, spo2: { value: 98, technical_valid: true }, surface_temperature: { value: 35, technical_valid: true } } }));
    render(<TrendChart results={results} />);
    const tabs = screen.getAllByRole('tab');
    tabs[0].focus();
    await user.keyboard('{ArrowRight}');
    expect(tabs[1]).toHaveFocus();
    expect(tabs[1]).toHaveAttribute('aria-selected', 'true');
    expect(tabs[0]).toHaveAttribute('tabindex', '-1');
    expect(screen.getByRole('tabpanel')).toHaveAttribute('aria-labelledby', tabs[1].id);
    await user.keyboard('{End}'); expect(tabs[2]).toHaveFocus();
    await user.keyboard('{Home}'); expect(tabs[0]).toHaveFocus();
    await user.selectOptions(screen.getByLabelText(/Chọn lần đo để đọc/), 'res_1');
    expect(screen.getByText(/Điểm đang chọn/)).toHaveTextContent('71.0');
    expect(screen.getByRole('region', { name: /cuộn ngang/ })).toHaveAttribute('tabindex', '0');
  });

  it('announces only coach instructions and does not mutate live text on a same-phase poll', () => {
    const request = { state: 'waiting_confirmation', device_phase: 'waiting_confirmation' };
    const { rerender } = render(<MeasurementCoach member={{ name: 'An' }} request={request} />);
    const status = screen.getByRole('status');
    const changes = vi.fn();
    const observer = new MutationObserver(changes);
    observer.observe(status, { subtree: true, childList: true, characterData: true });
    rerender(<MeasurementCoach member={{ name: 'An' }} request={{ ...request, status_revision: 9 }} />);
    expect(observer.takeRecords()).toHaveLength(0);
    expect(status).toHaveAttribute('aria-atomic', 'true');
    fireEvent.keyDown(status, { key: 'Tab' });
    observer.disconnect();
  });
});
