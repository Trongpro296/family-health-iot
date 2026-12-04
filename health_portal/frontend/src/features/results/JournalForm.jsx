import { useState } from 'react';
import { ApiError } from '../../api/index.js';
import { Badge, Button, ErrorBanner, Field } from '../../components/ui/index.js';
import {
  JOURNAL_ACTIVITY_OPTIONS,
  JOURNAL_TIME_OPTIONS,
  extractJournalDefaults,
} from './resultsUtils.js';

export default function JournalForm({
  visit,
  hasActiveRequest = false,
  api,
  onSaved,
  onReloadVisit,
}) {
  const initial = extractJournalDefaults(visit);
  const [timeOfDay, setTimeOfDay] = useState(initial.timeOfDay);
  const [activity, setActivity] = useState(initial.activity);
  const [note, setNote] = useState(initial.note);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [isConflict, setIsConflict] = useState(false);
  const [syncedVersion, setSyncedVersion] = useState(visit?.version);
  const [dirty, setDirty] = useState(false);
  const remoteChanged = dirty && visit?.version !== syncedVersion;

  if (!dirty && visit?.version !== syncedVersion) {
    setSyncedVersion(visit?.version);
    const next = extractJournalDefaults(visit);
    setTimeOfDay(next.timeOfDay);
    setActivity(next.activity);
    setNote(next.note);
  }

  const blockedByActiveRequest = Boolean(hasActiveRequest || visit?.active_request_id);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!api || !visit?._id || busy || blockedByActiveRequest || remoteChanged) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      const res = await api.tracking.saveVisitJournal(visit._id, {
        expectedVersion: syncedVersion,
        entry: {
          time_of_day: timeOfDay,
          activity,
          note: note.trim(),
        },
      });
      await onSaved?.(res, 'Đã lưu nhật ký sau đo; các chỉ số đã lưu được giữ nguyên.');
      setDirty(false);
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) {
        setIsConflict(true);
      }
      setError(err?.message || 'Chưa lưu được nhật ký lần theo dõi.');
    } finally {
      setBusy(false);
    }
  }

  async function handleReloadLatest() {
    if ((!onReloadVisit && !remoteChanged) || busy) return;
    setBusy(true);
    try {
      await onReloadVisit?.();
      setDirty(false);
      setError('');
      setIsConflict(false);
    } catch (err) {
      setError(err?.message || 'Chưa tải được nhật ký mới. Nội dung đang nhập vẫn được giữ.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="in-panel" aria-label="Nhật ký lần theo dõi sau đo">
      <div className="panel-head">
        <div>
          <h3>Nhật ký lần theo dõi</h3>
        </div>
        {visit?.family_journal?.updated_at && <Badge tone="neutral">Đã ghi nhật ký</Badge>}
      </div>

      <form className="in-form" onSubmit={handleSubmit} noValidate>
        {(error || remoteChanged) && (
          <ErrorBanner
            title={remoteChanged ? 'Nhật ký đã có bản cập nhật mới' : isConflict ? 'Xung đột phiên bản lượt theo dõi (409)' : 'Chưa lưu được nhật ký'}
            message={remoteChanged ? `${error ? `${error} ` : ''}Nội dung bạn đang nhập vẫn được giữ. Hãy sao chép phần muốn giữ trước khi tải lại lượt mới nhất; thao tác đó sẽ thay bản nháp bằng nội dung đã lưu.` : error}
            retryLabel={remoteChanged || (isConflict && onReloadVisit) ? 'Tải lại lượt mới nhất' : undefined}
            onRetry={remoteChanged || (isConflict && onReloadVisit) ? () => void handleReloadLatest() : undefined}
          />
        )}

        {blockedByActiveRequest && (
          <div className="in-notice" role="status">
            <span>
              Đang có yêu cầu đo hoạt động trên thiết bị. Chỉ lưu nhật ký sau khi phiên đo kết thúc.
            </span>
          </div>
        )}

        <div className="in-onset-grid">
          <Field
            label="Thời điểm trong ngày"
            optional
            renderControl={(props) => (
              <select
                {...props}
                name="journal_time_of_day"
                value={timeOfDay}
                onChange={(e) => { setDirty(true); setTimeOfDay(e.target.value); }}
                disabled={busy || blockedByActiveRequest}
              >
                {JOURNAL_TIME_OPTIONS.map((opt) => (
                  <option key={opt.value || 'empty'} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            )}
          />
          <Field
            label="Hoàn cảnh đo"
            optional
            renderControl={(props) => (
              <select
                {...props}
                name="journal_activity"
                value={activity}
                onChange={(e) => { setDirty(true); setActivity(e.target.value); }}
                disabled={busy || blockedByActiveRequest}
              >
                {JOURNAL_ACTIVITY_OPTIONS.map((opt) => (
                  <option key={opt.value || 'empty'} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            )}
          />
        </div>

        <Field
          label="Cảm nhận và ghi chú sau đo"
          optional
          hint="Tối đa 1000 ký tự"
          renderControl={(props) => (
            <textarea
              {...props}
              name="journal_note"
              rows={3}
              maxLength={1000}
              value={note}
              onChange={(e) => { setDirty(true); setNote(e.target.value); }}
              placeholder="Ví dụ: đỡ mệt hơn, ngủ ngon hơn hôm qua…"
              disabled={busy || blockedByActiveRequest}
            />
          )}
        />

        <div className="in-showcase-row">
          <Button
            variant="outline"
            type="submit"
            loading={busy}
            loadingLabel="Đang lưu nhật ký…"
            disabled={blockedByActiveRequest || remoteChanged}
          >
            Lưu nhật ký sau đo
          </Button>
        </div>
      </form>
    </section>
  );
}
