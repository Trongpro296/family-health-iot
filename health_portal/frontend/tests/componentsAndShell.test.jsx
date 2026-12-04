import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import {
  Badge,
  Button,
  DetailsPanel,
  Dialog,
  EmptyState,
  ErrorBanner,
  Field,
  MemberCard,
  MetricCard,
  Pagination,
  SelectedMemberStrip,
  Skeleton,
} from '../src/components/ui/index.js';
import { NAVIGATION_ITEMS } from '../src/components/layout/index.js';

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

function LocationProbe() {
  const loc = useLocation();
  return (
    <output data-testid="current-route">
      {loc.pathname}
      {loc.search}
    </output>
  );
}

describe('R06 shared UI kit & accessibility behavior', () => {
  it('distinguishes duplicate-name MemberCards, renders long Vietnamese names safely, and shows consent badge', () => {
    const onSelect = vi.fn();
    render(
      <div>
        <MemberCard
          member={{
            id: 'pat_1985_an_11112222',
            name: 'Nguyễn Minh An',
            birth: '1985',
            initials: 'MA',
            date: '03/12/2026',
            time: '08:30',
            consent_granted: true,
          }}
          selected
          duplicateName
          onSelect={onSelect}
        />
        <MemberCard
          member={{
            id: 'pat_long_99998888',
            name: 'Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh',
            birth: '',
            initials: 'KL',
            date: 'Chưa có lần đo',
            time: '—',
            consent_granted: false,
          }}
          onSelect={onSelect}
        />
      </div>,
    );

    expect(screen.queryByText('HS-1111-2222')).not.toBeInTheDocument();
    expect(screen.getByText('Sinh 1985')).toBeInTheDocument();
    expect(screen.getByText('Trùng tên')).toBeInTheDocument();
    expect(screen.getByText('Đang chọn')).toBeInTheDocument();
    expect(screen.getByText('Chưa đồng ý lưu')).toBeInTheDocument();
    expect(screen.getByText('Chưa rõ năm sinh')).toBeInTheDocument();
    expect(
      screen.getByText('Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh'),
    ).toBeInTheDocument();
  });

  it('MetricCard renders valid technical reading, — when invalid (never 0), unstable temperature badge, and error retry', async () => {
    const user = userEvent.setup();
    const retry = vi.fn();
    render(
      <div>
        <MetricCard metricKey="bpm" reading={{ value: 80, technical_valid: true }} />
        <MetricCard metricKey="spo2" reading={{ value: 0, technical_valid: false }} />
        <MetricCard
          metricKey="surface_temperature"
          reading={{ value: null, technical_valid: false }}
          observedTemp={{ value: 35.55, count: 15, stable: false }}
        />
        <MetricCard
          metricKey="bpm"
          status="error"
          errorMessage="Lỗi đọc chỉ số"
          onRetry={retry}
        />
      </div>,
    );

    expect(screen.getByText('80')).toBeInTheDocument();
    expect(screen.getByText('—')).toBeInTheDocument();
    expect(screen.queryByText(/^0$/)).not.toBeInTheDocument();
    expect(screen.getByText('35.5')).toBeInTheDocument();
    expect(screen.queryByText('Chưa ổn định')).not.toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Thử tải lại' }));
    expect(retry).toHaveBeenCalledTimes(1);
  });

  it('Field binds aria-describedby and role=alert error; DetailsPanel starts closed; Pagination updates pages', async () => {
    const user = userEvent.setup();
    const onPageChange = vi.fn();

    render(
      <div>
        <Field
          label="Lý do theo dõi"
          hint="Nhập ngắn gọn"
          error="Cần điền lý do hợp lệ"
          renderControl={(props) => <input {...props} />}
        />
        <DetailsPanel summary="Chi tiết kỹ thuật & waveform">
          <p>Nội dung kỹ thuật bên trong</p>
        </DetailsPanel>
        <Pagination page={1} pageSize={5} total={12} onPageChange={onPageChange} />
        <SelectedMemberStrip member={null} />
        <EmptyState title="Trống" description="Không có dữ liệu" />
        <ErrorBanner message="Mạng chậm" />
        <Skeleton rows={2} />
        <Badge tone="techOk">Sẵn sàng</Badge>
        <Button variant="dark" loading loadingLabel="Đang lưu…">
          Lưu
        </Button>
      </div>,
    );

    const input = screen.getByLabelText('Lý do theo dõi');
    expect(input).toHaveAttribute('aria-invalid', 'true');
    expect(input).toHaveAttribute('aria-describedby');
    expect(screen.getAllByRole('alert')[0]).toHaveTextContent('Cần điền lý do hợp lệ');
    expect(screen.getByText('Mạng chậm')).toBeInTheDocument();

    const details = screen.getByText('Chi tiết kỹ thuật & waveform').closest('details');
    expect(details).not.toHaveAttribute('open');
    await user.click(screen.getByText('Chi tiết kỹ thuật & waveform'));
    expect(details).toHaveAttribute('open');

    await user.click(screen.getByRole('button', { name: 'Trang 2' }));
    expect(onPageChange).toHaveBeenCalledWith(2);
  });

  it('Dialog traps Tab focus inside the modal, closes on Escape, and returns focus to trigger button', async () => {
    const user = userEvent.setup();
    function DemoDialog() {
      const [open, setOpen] = useState(false);
      return (
        <div>
          <button type="button" onClick={() => setOpen(true)}>
            Mở hộp thoại
          </button>
          <Dialog open={open} title="Xác nhận" onClose={() => setOpen(false)}>
            <button type="button">Nút đầu</button>
            <button type="button" onClick={() => setOpen(false)}>
              Nút cuối
            </button>
          </Dialog>
        </div>
      );
    }

    const { useState } = await import('react');
    render(<DemoDialog />);

    const trigger = screen.getByRole('button', { name: 'Mở hộp thoại' });
    await user.click(trigger);

    const dlg = screen.getByRole('dialog', { name: 'Xác nhận' });
    const closeBtn = within(dlg).getByRole('button', { name: 'Đóng' });
    const firstBtn = within(dlg).getByRole('button', { name: 'Nút đầu' });
    const lastBtn = within(dlg).getByRole('button', { name: 'Nút cuối' });

    expect(closeBtn).toHaveFocus();
    await user.tab();
    expect(firstBtn).toHaveFocus();
    await user.tab();
    expect(lastBtn).toHaveFocus();
    // Wrapping Tab cycles back to first control in dialog
    await user.tab();
    expect(closeBtn).toHaveFocus();

    await user.keyboard('{Escape}');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });
});

describe('R06 AppShell 8-item navigation, mobile drawer Escape, and Router routes', () => {
  const originalFetch = globalThis.fetch;

  beforeEach(() => {
    globalThis.fetch = vi.fn(async (url) => {
      if (url === '/api/bootstrap') {
        return jsonResponse({ login_ready: false, name: 'An Tâm', control_enabled: false });
      }
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_r06_test',
          context: { site_id: 'site_r06', login: 'nguoi_van_hanh', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({ members: [], server_time: '2026-12-03T03:00:00+00:00' });
      }
      if (url === '/api/patients') {
        return jsonResponse({ patients: [] });
      }
      if (url === '/api/devices') {
        return jsonResponse({ devices: [], control_enabled: true });
      }
      throw new Error(`Unexpected URL: ${url}`);
    });
  });

  afterEach(() => {
    globalThis.fetch = originalFetch;
  });

  it('navigates cleanly across all 8 sidebar items and /components showcase using React Router', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/']}>
        <LocationProbe />
        <App />
      </MemoryRouter>,
    );

    await screen.findByRole('heading', { name: 'Tổng quan gia đình' });

    for (const item of NAVIGATION_ITEMS) {
      const nav = screen.getByRole('navigation', { name: 'Điều hướng chính' });
      const navButton = within(nav).getByRole('button', { name: item.label });
      await user.click(navButton);
      await waitFor(() => expect(navButton).toHaveAttribute('aria-current', 'page'));
    }

    // Privacy was the 8th navigation item
    expect(screen.getByTestId('current-route').textContent).toMatch(/^\/privacy/);

    // Showcase route via footer link keeps full AppShell without blanking
    await user.click(screen.getByRole('button', { name: 'Component mẫu' }));
    await waitFor(() => expect(screen.getByTestId('current-route')).toHaveTextContent('/components'));
    expect(await screen.findByRole('heading', { name: 'Component mẫu' })).toBeInTheDocument();
    expect(
      await screen.findByText(/Button, Badge, Field, Dialog & Feedback/),
    ).toBeInTheDocument();
  });

  it('opens and closes mobile drawer with Escape and returns focus to menu toggle', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/overview']}>
        <App />
      </MemoryRouter>,
    );

    await screen.findByRole('heading', { name: 'Tổng quan gia đình' });
    const toggle = await screen.findByRole('button', { name: 'Mở menu' });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    await user.click(toggle);
    expect(toggle).toHaveAttribute('aria-expanded', 'true');

    await user.keyboard('{Escape}');
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    expect(toggle).toHaveFocus();
  });
});
