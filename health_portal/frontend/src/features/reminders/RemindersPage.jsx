import { useEffect, useRef, useState } from 'react';
import { ApiError } from '../../api/index.js';
import { Badge, Button, EmptyState, ErrorBanner, Field } from '../../components/ui/index.js';
import {
  WEEKDAY_OPTIONS,
  formatReminderFormState,
  formatReminderSummary,
  isReminderDue,
  validateReminderInput,
} from './reminderUtils.js';

export default function RemindersPage({
  member,
  members = [],
  api,
  sessionGeneration = 1,
  serverNowMs,
  onSelectMember,
  onRefreshMember,
  onReminderSaved,
  onOpenMembers,
  onOpenTracking,
  onNotify,
}) {
  const initialForm = formatReminderFormState(member?.reminder);
  const [enabled, setEnabled] = useState(initialForm.enabled);
  const [time, setTime] = useState(initialForm.time);
  const [weekdays, setWeekdays] = useState(initialForm.weekdays);
  const [savingMemberId, setSavingMemberId] = useState('');
  const [errorState, setErrorState] = useState({ memberId: '', message: '', isConflict: false });
  const [syncedKey, setSyncedKey] = useState('');

  const memberId = member?.id || '';
  const memberVersion = member?.version ?? 0;
  const currentKey = `${memberId}:v${memberVersion}`;

  if (memberId && currentKey !== syncedKey) {
    setSyncedKey(currentKey);
    const next = formatReminderFormState(member?.reminder);
    setEnabled(next.enabled);
    setTime(next.time);
    setWeekdays(next.weekdays);
    if (errorState.memberId !== memberId) {
      setErrorState({ memberId, message: '', isConflict: false });
    }
  }

  const latestContextRef = useRef({ memberId, sessionGeneration });
  useEffect(() => {
    latestContextRef.current = { memberId, sessionGeneration };
  }, [memberId, sessionGeneration]);

  if (!member) {
    return (
      <section className="in-panel narrow">
        <EmptyState
          icon="clock"
          title="Cần chọn thành viên gia đình"
          description="Mỗi thành viên có giờ và các ngày nhắc đo riêng trên website."
          actionLabel="Mở danh sách thành viên"
          onAction={onOpenMembers}
        />
      </section>
    );
  }

  const busy = savingMemberId === member.id;
  const activeError = errorState.memberId === member.id ? errorState : null;
  const dueNow = isReminderDue(member, serverNowMs);

  function toggleWeekday(dayValue) {
    setWeekdays((prev) =>
      prev.includes(dayValue)
        ? prev.filter((d) => d !== dayValue)
        : [...prev, dayValue].sort((a, b) => a - b),
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!api || !member?.id || busy) return;

    const checked = validateReminderInput({ enabled, time, weekdays });
    if (!checked.valid) {
      setErrorState({ memberId: member.id, message: checked.error, isConflict: false });
      return;
    }

    const targetMemberId = member.id;
    const targetVersion = member.version;
    const targetGen = sessionGeneration;

    setErrorState({ memberId: targetMemberId, message: '', isConflict: false });
    setSavingMemberId(targetMemberId);

    try {
      const res = await api.family.updatePreferences(targetMemberId, {
        expectedVersion: targetVersion,
        reminder: checked.payload,
      });

      // Discard stale session writes cleanly; always sync cache for same session
      if (latestContextRef.current.sessionGeneration !== targetGen) {
        return;
      }
      await onReminderSaved?.(res?.patient, { targetMemberId, targetGen });

      // Never overwrite current form/error if user already switched to another member mid-save
      if (latestContextRef.current.memberId === targetMemberId) {
        setErrorState({ memberId: targetMemberId, message: '', isConflict: false });
      }
      onNotify?.('Đã lưu lịch nhắc.');
    } catch (err) {
      if (latestContextRef.current.sessionGeneration !== targetGen) return;
      if (latestContextRef.current.memberId !== targetMemberId) return;
      setErrorState({
        memberId: targetMemberId,
        message: err?.message || 'Chưa lưu được lịch nhắc cho thành viên này.',
        isConflict: Boolean(err instanceof ApiError && err.isConflict),
      });
    } finally {
      setSavingMemberId((prev) => (prev === targetMemberId ? '' : prev));
    }
  }

  async function handleReloadLatest() {
    if (!onRefreshMember || !member?.id || busy) return;
    setSavingMemberId(member.id);
    try {
      await onRefreshMember(member.id);
      setErrorState({ memberId: member.id, message: '', isConflict: false });
    } catch (err) {
      setErrorState({
        memberId: member.id,
        message: err?.message || 'Chưa tải lại được hồ sơ mới nhất.',
        isConflict: false,
      });
    } finally {
      setSavingMemberId('');
    }
  }

  return (
    <div className="in-focus-stack">
      <section className="in-panel narrow" aria-label="Cấu hình lịch nhắc đo theo thành viên">
        <div className="panel-head">
          <div>
            <h2>Lịch nhắc của {member.name}</h2>
            <p>
              {formatReminderSummary(member.reminder)}
            </p>
          </div>
          <Badge tone={dueNow ? 'warning' : member.reminder?.enabled ? 'techOk' : 'neutral'}>
            {dueNow ? 'Đang đến giờ nhắc' : member.reminder?.enabled ? 'Đã cấu hình' : 'Chưa bật'}
          </Badge>
        </div>

        <div className="in-showcase-pad">
          <Field
            label="Thành viên áp dụng"
            renderControl={(props) => (
              <select
                {...props}
                aria-label="Thành viên lịch nhắc"
                value={member.id}
                onChange={(e) => onSelectMember?.(e.target.value)}
              >
                {members.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name} ({m.birth})
                  </option>
                ))}
              </select>
            )}
          />
        </div>

        <form className="in-form" onSubmit={handleSubmit} noValidate>
          {activeError?.message && (
            <ErrorBanner
              title={
                activeError.isConflict
                  ? 'Xung đột phiên bản hồ sơ (409)'
                  : 'Chưa lưu được lịch nhắc'
              }
              message={activeError.message}
              retryLabel={
                activeError.isConflict && onRefreshMember ? 'Tải lại hồ sơ mới nhất' : undefined
              }
              onRetry={
                activeError.isConflict && onRefreshMember ? () => void handleReloadLatest() : undefined
              }
            />
          )}

          <label className="check-line">
            <input
              type="checkbox"
              name="reminder_enabled"
              checked={enabled}
              onChange={(e) => setEnabled(e.target.checked)}
              disabled={busy}
            />{' '}
            Bật nhắc đo định kỳ cho {member.name}
          </label>

          <Field
            label="Giờ nhắc (UTC+7)"
            hint="Áp dụng cố định theo giờ Việt Nam."
            renderControl={(props) => (
              <input
                {...props}
                type="time"
                name="reminder_time"
                value={time}
                onChange={(e) => setTime(e.target.value)}
                required
                disabled={busy}
              />
            )}
          />

          <fieldset className="in-weekday-fieldset" disabled={busy}>
            <legend>Ngày trong tuần (T2–CN)</legend>
            <div className="day-options in-weekday-grid">
              {WEEKDAY_OPTIONS.map((opt) => {
                const active = weekdays.includes(opt.value);
                return (
                  <label key={opt.value} className={active ? 'is-checked' : undefined}>
                    <input
                      type="checkbox"
                      name="weekday"
                      value={opt.value}
                      checked={active}
                      onChange={() => toggleWeekday(opt.value)}
                    />
                    <span>{opt.label}</span>
                  </label>
                );
              })}
            </div>
          </fieldset>

          <div className="in-showcase-row">
            <Button
              variant="dark"
              type="submit"
              loading={busy}
              loadingLabel="Đang lưu lịch nhắc…"
            >
              Lưu lịch nhắc
            </Button>
            {onOpenTracking && (
              <Button variant="outline" onClick={() => onOpenTracking(member.id)}>
                Mở màn hình theo dõi
              </Button>
            )}
          </div>
        </form>
      </section>
    </div>
  );
}
