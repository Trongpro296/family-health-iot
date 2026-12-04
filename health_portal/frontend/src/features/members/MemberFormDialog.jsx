import { useState } from 'react';
import { ApiError, runWithIdempotentIntent } from '../../api/index.js';
import { Button, Dialog, ErrorBanner, Field } from '../../components/ui/index.js';
import { normalizeMember, validateAndBuildBirth } from './memberUtils.js';
import TelegramConnection from './TelegramConnection.jsx';

function initialFormState(member) {
  if (!member) {
    return {
      displayName: '',
      birthMode: 'unknown',
      yearValue: '',
      dateValue: '',
      consentGranted: true,
    };
  }
  const birthRaw = member.birthRaw || null;
  return {
    displayName: member.name || '',
    birthMode: birthRaw?.precision === 'year' ? 'year' : birthRaw?.precision === 'date' ? 'date' : 'unknown',
    yearValue: birthRaw?.precision === 'year' ? String(birthRaw.value) : '',
    dateValue: birthRaw?.precision === 'date' ? String(birthRaw.value) : '',
    consentGranted: Boolean(member.consent_granted),
  };
}

function MemberFormBody({ member, onClose, onSaved, api, intents, onConflictReload }) {
  const isEdit = Boolean(member);
  const [form, setForm] = useState(() => initialFormState(member));
  const [busy, setBusy] = useState(false);
  const [fieldError, setFieldError] = useState({});
  const [submitError, setSubmitError] = useState('');
  const [isConflict, setIsConflict] = useState(false);
  const [connectTelegram, setConnectTelegram] = useState(false);
  const [createdMember, setCreatedMember] = useState(null);
  const [telegramLink, setTelegramLink] = useState(null);
  const [telegramError, setTelegramError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    if (busy) return;

    const trimmedName = form.displayName.normalize('NFC').trim();
    if (!trimmedName || trimmedName.length > 120) {
      setFieldError({ displayName: 'Nhập tên thành viên hợp lệ (1–120 ký tự).' });
      return;
    }

    const birthCheck = validateAndBuildBirth({
      mode: form.birthMode,
      year: form.yearValue,
      dateValue: form.dateValue,
    });
    if (!birthCheck.valid) {
      setFieldError({ birth: birthCheck.error });
      return;
    }

    setFieldError({});
    setSubmitError('');
    setIsConflict(false);
    setBusy(true);

    try {
      if (isEdit) {
        const res = await api.members.updateMember(member.id, {
          expectedVersion: member.version,
          displayName: trimmedName,
          birth: birthCheck.birth,
          consentGranted: Boolean(form.consentGranted),
        });
        await onSaved?.(res.patient, { mode: 'edit' });
      } else {
        const res = await runWithIdempotentIntent(intents, 'member:create', {
          mutate: (operationId) =>
            api.members.createMember({
              displayName: trimmedName,
              birth: birthCheck.birth,
              consentGranted: Boolean(form.consentGranted),
              operationId,
            }),
          reload: async (createdRes) => {
            await onSaved?.(createdRes.patient, { mode: 'create' });
          },
        });
        if (connectTelegram) {
          setCreatedMember(normalizeMember(res.patient));
          try {
            const linked = await api.family.createTelegramLink(res.patient._id);
            setTelegramLink(linked.telegram);
          } catch (err) {
            setTelegramError(err?.message || 'Hồ sơ đã lưu. Bạn có thể kết nối Telegram sau.');
          }
          return;
        }
      }
      onClose?.();
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) {
        setIsConflict(true);
      }
      setSubmitError(err?.message || 'Chưa lưu được hồ sơ thành viên.');
    } finally {
      setBusy(false);
    }
  }

  if (createdMember) return (
    <div className="in-showcase-pad in-showcase-stack">
      <p role="status">Đã tạo hồ sơ <strong>{createdMember.name}</strong>.</p>
      {busy ? <p role="status">Đang tạo liên kết Telegram…</p> : <>
        {telegramError && <ErrorBanner message={telegramError} />}
        <TelegramConnection key={createdMember.id} member={createdMember} api={api} initialLink={telegramLink} inline />
      </>}
      <Button variant="outline" disabled={busy} onClick={() => onClose?.()}>Hoàn tất</Button>
    </div>
  );

  return (
    <form className="in-form" onSubmit={handleSubmit} noValidate>
      {submitError && (
        <ErrorBanner
          title={isConflict ? 'Xung đột phiên bản hồ sơ (409)' : 'Chưa lưu được hồ sơ'}
          message={submitError}
          retryLabel={isConflict && onConflictReload ? 'Tải lại phiên bản mới' : undefined}
          onRetry={isConflict && onConflictReload ? () => void onConflictReload(member?.id) : undefined}
        />
      )}

      <Field
        label="Họ và tên thành viên"
        error={fieldError.displayName || ''}
        renderControl={(props) => (
          <input
            {...props}
            name="display_name"
            value={form.displayName}
            onChange={(e) => setForm((f) => ({ ...f, displayName: e.target.value }))}
            placeholder="Ví dụ: Nguyễn Minh An"
            maxLength={120}
            required
            disabled={busy}
          />
        )}
      />

      <Field
        label="Thông tin năm / ngày sinh"
        renderControl={(props) => (
          <select
            {...props}
            name="birth_mode"
            value={form.birthMode}
            onChange={(e) => setForm((f) => ({ ...f, birthMode: e.target.value }))}
            disabled={busy}
          >
            <option value="unknown">Chưa rõ năm sinh</option>
            <option value="year">Chỉ biết năm sinh</option>
            <option value="date">Biết đầy đủ ngày sinh</option>
          </select>
        )}
      />

      {form.birthMode === 'year' && (
        <Field
          label="Năm sinh"
          error={fieldError.birth || ''}
          renderControl={(props) => (
            <input
              {...props}
              type="number"
              name="birth_year"
              min="1896"
              max={new Date().getFullYear()}
              value={form.yearValue}
              onChange={(e) => setForm((f) => ({ ...f, yearValue: e.target.value }))}
              placeholder="Ví dụ: 1998"
              disabled={busy}
            />
          )}
        />
      )}

      {form.birthMode === 'date' && (
        <Field
          label="Ngày sinh"
          error={fieldError.birth || ''}
          renderControl={(props) => (
            <input
              {...props}
              type="date"
              name="birth_date"
              value={form.dateValue}
              onChange={(e) => setForm((f) => ({ ...f, dateValue: e.target.value }))}
              disabled={busy}
            />
          )}
        />
      )}

      <label className="check-line">
        <input
          type="checkbox"
          name="consent_granted"
          checked={form.consentGranted}
          onChange={(e) => setForm((f) => ({ ...f, consentGranted: e.target.checked }))}
          disabled={busy}
        />{' '}
        Thành viên đã đồng ý lưu hồ sơ theo dõi sức khỏe
      </label>

      {!isEdit && <label className="check-line">
        <input type="checkbox" checked={connectTelegram} onChange={(event) => setConnectTelegram(event.target.checked)} disabled={busy || !form.consentGranted} />{' '}
        Kết nối Telegram sau khi tạo hồ sơ
      </label>}

      <div className="in-showcase-row">
        <Button variant="outline" onClick={() => onClose?.()} disabled={busy}>
          Hủy
        </Button>
        <Button variant="dark" type="submit" loading={busy} loadingLabel="Đang lưu hồ sơ…">
          {isEdit ? 'Lưu thay đổi' : 'Tạo hồ sơ thành viên'}
        </Button>
      </div>
    </form>
  );
}

export default function MemberFormDialog({
  open,
  member = null,
  formKey,
  onClose,
  onSaved,
  api,
  intents,
  onConflictReload,
}) {
  const title = member ? `Chỉnh sửa hồ sơ · ${member.name}` : 'Thêm thành viên gia đình';
  return (
    <Dialog open={open} title={title} onClose={onClose}>
      {open && (
        <MemberFormBody
          key={formKey || member?.id || 'new'}
          member={member}
          onClose={onClose}
          onSaved={onSaved}
          api={api}
          intents={intents}
          onConflictReload={onConflictReload}
        />
      )}
    </Dialog>
  );
}
