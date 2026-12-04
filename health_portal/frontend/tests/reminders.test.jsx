import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createAppQueryClient } from '../src/app/queryClient.js';
import ReminderBanner from '../src/features/reminders/ReminderBanner.jsx';
import {
  computeDueReminders,
  formatReminderFormState,
  isReminderDue,
  toVnClockParts,
  toVnDayFromIso,
  useReminderClock,
  validateReminderInput,
} from '../src/features/reminders/index.js';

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
  return <output data-testid="r19-route">{`${loc.pathname}${loc.search}`}</output>;
}

function ClockProbe({ enabled, serverTimeOffsetMs }) {
  const { serverNowMs } = useReminderClock({ enabled, serverTimeOffsetMs });
  return <output data-testid="clock-ms">{String(serverNowMs)}</output>;
}

describe('R19 Per-Member Reminders (UTC+7 logic, clock & UI safety)', () => {
  it('acknowledges only the chosen reminder before opening measurement and leaves failures retryable', async () => {
    const user = userEvent.setup();
    const member = { id: 'pat_selected', name: 'Trọng', reminder: { time: '14:28' } };
    const open = vi.fn();
    const saved = vi.fn();
    const notify = vi.fn();
    const action = vi.fn().mockRejectedValueOnce(new Error('Mất kết nối')).mockResolvedValue({ patient: { _id: member.id } });
    render(<ReminderBanner dueMembers={[member]} api={{ family: { postReminderAction: action } }} onActionDone={saved} onOpenMeasurement={open} onNotify={notify} />);
    await user.click(screen.getByRole('button', { name: 'Mở đo' }));
    expect(notify).toHaveBeenCalledWith('Mất kết nối');
    expect(open).not.toHaveBeenCalled();
    expect(saved).not.toHaveBeenCalled();
    await user.click(screen.getByRole('button', { name: 'Mở đo' }));
    expect(action).toHaveBeenLastCalledWith(member.id, { action: 'done' });
    expect(saved).toHaveBeenCalledWith({ _id: member.id }, member.id, 'done');
    expect(open).toHaveBeenCalledWith(member.id);
    expect(saved.mock.invocationCallOrder[0]).toBeLessThan(open.mock.invocationCallOrder[0]);
  });
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it('handles UTC+7 rollover, weekdays, snooze and done without suppressing measured-today reminders', () => {
    expect(formatReminderFormState(null)).toEqual({
      enabled: false,
      time: '08:00',
      weekdays: [0, 1, 2, 3, 4, 5, 6],
    });

    // 2026-12-03T16:55:00Z == 2026-12-03 23:55 UTC+7 (Thursday -> weekday 3)
    const beforeMidnightMs = Date.parse('2026-12-03T16:55:00+00:00');
    expect(toVnClockParts(beforeMidnightMs)).toEqual({
      vnDate: '2026-12-03',
      hhmm: '23:55',
      weekday: 3,
    });

    // 2026-12-03T17:05:00Z == 2026-12-04 00:05 UTC+7 (Friday -> weekday 4)
    const afterMidnightMs = Date.parse('2026-12-03T17:05:00+00:00');
    expect(toVnClockParts(afterMidnightMs)).toEqual({
      vnDate: '2026-12-04',
      hhmm: '00:05',
      weekday: 4,
    });

    // 2026-12-06T03:00:00Z == Sunday 10:00 UTC+7 -> weekday 6 (CN)
    const sundayMorningMs = Date.parse('2026-12-06T03:00:00+00:00');
    expect(toVnClockParts(sundayMorningMs).weekday).toBe(6);

    const baseMember = {
      id: 'pat_a',
      name: 'Nguyễn Minh An',
      reminder: {
        enabled: true,
        time: '00:05',
        weekdays: [4],
        snoozed_until: null,
        acknowledged_date: null,
      },
      lastMeasurementAt: null,
    };

    expect(isReminderDue(baseMember, beforeMidnightMs)).toBe(false);
    expect(isReminderDue(baseMember, afterMidnightMs)).toBe(true);
    expect(isReminderDue({ ...baseMember, reminder: { ...baseMember.reminder, weekdays: [0] } }, afterMidnightMs)).toBe(false);

    // Snoozed until 00:20 VN -> hidden at 00:05, visible at 00:20
    const snoozedMember = {
      ...baseMember,
      reminder: { ...baseMember.reminder, snoozed_until: '2026-12-03T17:20:00+00:00' },
    };
    expect(isReminderDue(snoozedMember, afterMidnightMs)).toBe(false);
    expect(isReminderDue(snoozedMember, Date.parse('2026-12-03T17:20:00+00:00'))).toBe(true);

    // Done for 2026-12-04 -> hidden on 2026-12-04, due on next matching weekday
    const doneMember = {
      ...baseMember,
      reminder: { ...baseMember.reminder, acknowledged_date: '2026-12-04' },
    };
    expect(isReminderDue(doneMember, afterMidnightMs)).toBe(false);
    expect(isReminderDue(doneMember, Date.parse('2026-12-10T17:05:00+00:00'))).toBe(true);

    // Measurements do not suppress scheduled reminders, including later the same VN day.
    expect(
      isReminderDue({ ...baseMember, lastMeasurementAt: '2026-12-03T16:59:00+00:00' }, afterMidnightMs),
    ).toBe(true);
    expect(
      toVnDayFromIso('2026-12-03T17:01:00+00:00'),
    ).toBe('2026-12-04');
    expect(
      isReminderDue({ ...baseMember, lastMeasurementAt: '2026-12-03T17:01:00+00:00' }, afterMidnightMs),
    ).toBe(true);

    expect(computeDueReminders([baseMember, doneMember], afterMidnightMs).map((m) => m.id)).toEqual([
      'pat_a',
    ]);

    expect(validateReminderInput({ enabled: true, time: '99:00', weekdays: [0] }).valid).toBe(false);
    expect(validateReminderInput({ enabled: true, time: '08:00', weekdays: [] }).valid).toBe(false);
    expect(validateReminderInput({ enabled: true, time: '08:00', weekdays: [5, 1, 5] })).toEqual({
      valid: true,
      payload: { enabled: true, time: '08:00', weekdays: [1, 5] },
      error: '',
    });
  });

  it('useReminderClock advances every 60s with server offset and triggers zero network calls', async () => {
    vi.useFakeTimers();
    const baseMs = Date.parse('2026-12-03T01:00:00+00:00');
    vi.setSystemTime(baseMs);
    const fetchSpy = vi.spyOn(globalThis, 'fetch');

    render(<ClockProbe enabled serverTimeOffsetMs={5000} />);
    expect(screen.getByTestId('clock-ms').textContent).toBe(String(baseMs + 5000));

    await act(async () => {
      await vi.advanceTimersByTimeAsync(60_000);
    });
    expect(screen.getByTestId('clock-ms').textContent).toBe(String(baseMs + 65_000));
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it('defaults to disabled when unset, saves per member with version check, reloads cleanly, and handles 409 conflicts', async () => {
    const user = userEvent.setup();
    let storedReminder = null;
    let storedVersion = 1;
    let forceConflictOnce = false;

    const makePatA = () => ({
      _id: 'pat_a_11112222',
      display_name: 'Nguyễn Minh An',
      birth: { precision: 'year', value: 1988 },
      consent_granted: true,
      version: storedVersion,
      last_measurement_at: null,
      family_reminder: storedReminder,
    });

    const fetchMock = vi.fn(async (url, init = {}) => {
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false, control_enabled: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_r19',
          context: { site_id: 'site_1', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [makePatA()],
          server_time: '2026-12-03T03:00:00+00:00', // 10:00 UTC+7 Thursday (weekday 3)
        });
      }
      if (url === '/api/family/pat_a_11112222/history') {
        return jsonResponse({ patient_id: 'pat_a_11112222', visits: [], results: [] });
      }
      if (url === '/api/devices') {
        return jsonResponse({ devices: [], server_time: '2026-12-03T03:00:00+00:00' });
      }
      if (
        (url === '/api/family/pat_a_11112222' || url === '/api/patients/pat_a_11112222') &&
        (!init.method || init.method === 'GET')
      ) {
        return jsonResponse({ patient: makePatA() });
      }
      if (url === '/api/family/pat_a_11112222/preferences' && init.method === 'POST') {
        const body = JSON.parse(init.body);
        if (forceConflictOnce) {
          forceConflictOnce = false;
          storedVersion = 3;
          return jsonResponse({ error: 'conflict', message: 'Hồ sơ vừa được cập nhật nơi khác.' }, 409);
        }
        expect(body.expected_version).toBe(storedVersion);
        storedVersion += 1;
        storedReminder = {
          ...body.reminder,
          snoozed_until: null,
          acknowledged_date: null,
        };
        return jsonResponse({ patient: makePatA() });
      }
      return jsonResponse({ ok: true });
    });
    vi.stubGlobal('fetch', fetchMock);

    const renderRemindersApp = () =>
      render(
        <AppProviders queryClient={createAppQueryClient()}>
          <MemoryRouter initialEntries={['/members/pat_a_11112222/reminders']}>
            <LocationProbe />
            <App />
          </MemoryRouter>
        </AppProviders>,
      );

    renderRemindersApp();

    const toggle = await screen.findByRole('checkbox', {
      name: /Bật nhắc đo định kỳ cho Nguyễn Minh An/i,
    });
    expect(toggle).not.toBeChecked();
    expect(
      screen.queryByText(/Chỉ nhắc khi bạn đang mở website và đã đăng nhập/i),
    ).not.toBeInTheDocument();
    expect(screen.queryByText(/Trạng thái hôm nay/)).not.toBeInTheDocument();
    expect(window.localStorage.length).toBe(0);

    await user.click(toggle);
    const timeInput = screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i);
    await user.clear(timeInput);
    await user.type(timeInput, '09:30');
    await user.click(screen.getByRole('button', { name: 'Lưu lịch nhắc' }));

    await waitFor(() => {
      expect(storedVersion).toBe(2);
      expect(storedReminder).toEqual({
        enabled: true,
        time: '09:30',
        weekdays: [0, 1, 2, 3, 4, 5, 6],
        snoozed_until: null,
        acknowledged_date: null,
      });
    });

    // Banner now appears because 10:00 >= 09:30 UTC+7 on Thursday (weekday 3)
    expect(await screen.findByText(/Đến giờ theo dõi định kỳ: Nguyễn Minh An/i)).toBeInTheDocument();

    // Conflict 409 handling + reload latest profile
    forceConflictOnce = true;
    await user.click(screen.getByRole('button', { name: 'Lưu lịch nhắc' }));
    expect(await screen.findByText(/Xung đột phiên bản hồ sơ \(409\)/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Tải lại hồ sơ mới nhất' }));
    await waitFor(() => {
      expect(screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i)).toHaveValue('09:30');
      expect(screen.queryByText(/Lưu theo hồ sơ v/i)).not.toBeInTheDocument();
    });

    // Fresh reload keeps saved schedule from server
    cleanup();
    renderRemindersApp();
    const reloadedToggle = await screen.findByRole('checkbox', {
      name: /Bật nhắc đo định kỳ cho Nguyễn Minh An/i,
    });
    expect(reloadedToggle).toBeChecked();
    expect(screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i)).toHaveValue('09:30');
  });

  it('guards against late save overwriting newly selected member and supports banner Mở đo / snooze / done without auto-starting ESP32', async () => {
    const user = userEvent.setup();
    let patA = {
      _id: 'pat_a_11112222',
      display_name: 'Nguyễn Minh An',
      birth: { precision: 'year', value: 1988 },
      consent_granted: true,
      version: 1,
      last_measurement_at: null,
      family_reminder: {
        enabled: true,
        time: '08:00',
        weekdays: [0, 1, 2, 3, 4, 5, 6],
        snoozed_until: null,
        acknowledged_date: null,
      },
    };
    const patB = {
      _id: 'pat_b_33334444',
      display_name: 'Trần Thu Hà',
      birth: { precision: 'year', value: 1992 },
      consent_granted: true,
      version: 1,
      last_measurement_at: null,
      family_reminder: {
        enabled: false,
        time: '21:15',
        weekdays: [1, 3],
        snoozed_until: null,
        acknowledged_date: null,
      },
    };

    let resolveLateSave;
    const calledUrls = [];

    const fetchMock = vi.fn(async (url, init = {}) => {
      calledUrls.push(`${init.method || 'GET'} ${url}`);
      if (url === '/api/bootstrap') return jsonResponse({ login_ready: false, control_enabled: true });
      if (url === '/api/session') {
        return jsonResponse({
          demo: true,
          control_enabled: true,
          csrf: 'csrf_r19_2',
          context: { site_id: 'site_1', login: 'bo_an', role: 'operator' },
        });
      }
      if (url === '/api/family') {
        return jsonResponse({
          members: [patA, patB],
          server_time: '2026-12-03T03:00:00+00:00', // 10:00 UTC+7 Thursday
        });
      }
      if (url.endsWith('/history')) {
        return jsonResponse({ patient_id: 'pat_a_11112222', visits: [], results: [] });
      }
      if (url === '/api/devices') {
        return jsonResponse({ devices: [], server_time: '2026-12-03T03:00:00+00:00' });
      }
      if (url === '/api/family/pat_a_11112222/preferences' && init.method === 'POST') {
        const body = JSON.parse(init.body);
        return new Promise((resolve) => {
          resolveLateSave = () => {
            patA = {
              ...patA,
              version: patA.version + 1,
              family_reminder: { ...patA.family_reminder, ...body.reminder },
            };
            resolve(jsonResponse({ patient: patA }));
          };
        });
      }
      if (url === '/api/family/pat_a_11112222/reminder-action' && init.method === 'POST') {
        const body = JSON.parse(init.body);
        if (body.action === 'snooze') {
          patA = {
            ...patA,
            family_reminder: { ...patA.family_reminder, snoozed_until: '2026-12-03T03:15:00+00:00' },
          };
        } else if (body.action === 'done') {
          patA = {
            ...patA,
            family_reminder: { ...patA.family_reminder, acknowledged_date: '2026-12-03' },
          };
        }
        return jsonResponse({ patient: patA });
      }
      return jsonResponse({ ok: true });
    });
    vi.stubGlobal('fetch', fetchMock);

    render(
      <AppProviders queryClient={createAppQueryClient()}>
        <MemoryRouter initialEntries={['/members/pat_a_11112222/reminders']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // Wait for due banner for patA + snooze it
    expect(await screen.findByText(/Đến giờ theo dõi định kỳ: Nguyễn Minh An/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Để sau 15 phút' }));
    await waitFor(() => {
      expect(screen.queryByText(/Đến giờ theo dõi định kỳ/i)).not.toBeInTheDocument();
    });

    // Re-trigger due by advancing time beyond snoozed_until? Actually let's test mid-save member switch now:
    const timeInput = screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i);
    await user.clear(timeInput);
    await user.type(timeInput, '19:45');
    await user.click(screen.getByRole('button', { name: 'Lưu lịch nhắc' }));
    await waitFor(() => {
      expect(typeof resolveLateSave).toBe('function');
    });

    // Immediately switch to Trần Thu Hà BEFORE patA save resolves
    await user.selectOptions(screen.getByLabelText('Thành viên lịch nhắc'), 'pat_b_33334444');
    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /Lịch nhắc của Trần Thu Hà/i })).toBeInTheDocument();
      expect(screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i)).toHaveValue('21:15');
    });

    // Now patA late response arrives — MUST NOT overwrite Trần Thu Hà's time or switch away
    await act(async () => {
      resolveLateSave();
    });
    expect(screen.getByRole('heading', { name: /Lịch nhắc của Trần Thu Hà/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/Giờ nhắc \(UTC\+7\)/i)).toHaveValue('21:15');
    expect(patA.family_reminder.time).toBe('19:45');

    // Now test banner "Mở đo" (opens tracking without auto-starting ESP32) and "Bỏ nhắc hôm nay"
    // Switch back to patA with an active due schedule (08:00) on fresh render
    cleanup();
    patA = {
      ...patA,
      family_reminder: {
        enabled: true,
        time: '08:00',
        weekdays: [0, 1, 2, 3, 4, 5, 6],
        snoozed_until: null,
        acknowledged_date: null,
      },
    };
    render(
      <AppProviders queryClient={createAppQueryClient()}>
        <MemoryRouter initialEntries={['/overview']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    expect(await screen.findByText(/Đến giờ theo dõi định kỳ: Nguyễn Minh An/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Mở đo' }));
    await waitFor(() => {
      expect(screen.getByTestId('r19-route').textContent).toBe('/members/pat_a_11112222/tracking');
    });
    expect(calledUrls.some((u) => u.startsWith('POST /api/measurements'))).toBe(false);

    await waitFor(() => {
      expect(screen.queryByText(/Đến giờ theo dõi định kỳ/i)).not.toBeInTheDocument();
    });
    expect(screen.queryByRole('button', { name: 'Bỏ nhắc hôm nay' })).not.toBeInTheDocument();
    expect(patA.family_reminder.acknowledged_date).toBe('2026-12-03');
  });
});
