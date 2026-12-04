import { useState } from 'react';
import { ApiError, runWithIdempotentIntent } from '../../api/index.js';
import { Button, DetailsPanel, ErrorBanner, Field, Icon } from '../../components/ui/index.js';
import { buildRoutineAnswers } from './trackingUtils.js';

export default function RoutineForm({
  member,
  api,
  intents,
  onCreated,
  onRefreshMember,
}) {
  const [reason, setReason] = useState('Đo định kỳ');
  const [timeOfDay, setTimeOfDay] = useState('');
  const [activityContext, setActivityContext] = useState('');
  const [selfNote, setSelfNote] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [isConflict, setIsConflict] = useState(false);

  const intentKey = `visit:routine:${member.id}`;

  async function handleSubmit(event) {
    event.preventDefault();
    if (busy || !member?.consent_granted) return;
    if (!confirmed) {
      setError(`Vui lòng xác nhận đã chọn đúng ${member.name}.`);
      return;
    }

    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      const answers = buildRoutineAnswers({ timeOfDay, activityContext, selfNote });
      await runWithIdempotentIntent(intents, intentKey, {
        mutate: (operationId) =>
          api.tracking.createRoutineVisit({
            patientId: member.id,
            expectedPatientVersion: member.version,
            confirmed: true,
            reason: reason.trim() || 'Đo định kỳ',
            answers,
            operationId,
          }),
        reload: async (res) => {
          await onCreated?.(res);
        },
      });
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) {
        setIsConflict(true);
      }
      setError(err?.message || 'Chưa chuẩn bị được lần đo định kỳ.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="in-form" onSubmit={handleSubmit} noValidate>
      

      {error && (
        <ErrorBanner
          title={isConflict ? 'Thông tin thành viên vừa thay đổi (409)' : 'Chưa tạo được lần đo định kỳ'}
          message={error}
          retryLabel={isConflict && onRefreshMember ? 'Tải lại hồ sơ mới nhất' : undefined}
          onRetry={isConflict && onRefreshMember ? () => void onRefreshMember(member.id) : undefined}
        />
      )}

      {!member.consent_granted && (
        <p className="in-field-error" role="alert">
          Hồ sơ chưa có sự đồng ý lưu hiện hành. Hãy bật đồng ý trong mục Thành viên trước khi tiếp tục.
        </p>
      )}

      <Field
        label="Mục đích"
        optional
        
        renderControl={(props) => (
          <input
            {...props}
            name="reason"
            maxLength={500}
            value={reason}
            onChange={(e) => {
              setReason(e.target.value);
              intents?.reset(intentKey);
            }}
            disabled={busy}
          />
        )}
      />

      <DetailsPanel summary="Thêm hoàn cảnh và cảm nhận (tùy chọn)">
        <div className="in-tracking-subfields">
          <Field
            label="Thời điểm trong ngày"
            optional
            renderControl={(props) => (
              <select
                {...props}
                name="time_of_day"
                value={timeOfDay}
                onChange={(e) => {
                  setTimeOfDay(e.target.value);
                  intents?.reset(intentKey);
                }}
                disabled={busy}
              >
                <option value="">Chưa ghi nhận</option>
                <option value="morning">Buổi sáng</option>
                <option value="afternoon">Buổi chiều</option>
                <option value="evening">Buổi tối</option>
                <option value="unknown">Chưa rõ</option>
              </select>
            )}
          />
          <Field
            label="Hoàn cảnh đo"
            optional
            renderControl={(props) => (
              <select
                {...props}
                name="activity_context"
                value={activityContext}
                onChange={(e) => {
                  setActivityContext(e.target.value);
                  intents?.reset(intentKey);
                }}
                disabled={busy}
              >
                <option value="">Chưa ghi nhận</option>
                <option value="resting">Đang nghỉ</option>
                <option value="after_activity">Sau vận động</option>
                <option value="other">Hoàn cảnh khác</option>
                <option value="unknown">Chưa rõ</option>
              </select>
            )}
          />
          <Field
            label="Cảm nhận hoặc lưu ý"
            optional
            renderControl={(props) => (
              <textarea
                {...props}
                name="self_note"
                maxLength={500}
                rows={2}
                value={selfNote}
                onChange={(e) => {
                  setSelfNote(e.target.value);
                  intents?.reset(intentKey);
                }}
                placeholder="Ví dụ: ngủ đủ giấc, hơi mệt nhẹ sau đi bộ..."
                disabled={busy}
              />
            )}
          />
        </div>
      </DetailsPanel>

      <label className="check-line">
        <input
          type="checkbox"
          name="confirmed"
          checked={confirmed}
          onChange={(e) => setConfirmed(e.target.checked)}
          disabled={busy}
        />{' '}
        Đã đối chiếu đúng {member.name}
      </label>

      <Button
        variant="dark"
        type="submit"
        loading={busy}
        loadingLabel="Đang chuẩn bị lần đo định kỳ…"
        disabled={!member.consent_granted}
      >
        Chuẩn bị đo định kỳ <Icon name="arrow" size={16} />
      </Button>

      
    </form>
  );
}
