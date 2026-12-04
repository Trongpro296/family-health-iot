import { useState } from 'react';
import { ApiError, runWithIdempotentIntent } from '../../api/index.js';
import { Button, ErrorBanner, Field, Icon } from '../../components/ui/index.js';
import { INTAKE_SCHEMA_VERSION } from './trackingUtils.js';

export default function IntakeCreateForm({
  member,
  api,
  intents,
  onCreated,
  onRefreshMember,
}) {
  const [reason, setReason] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [isConflict, setIsConflict] = useState(false);

  const intentKey = `visit:intake:${member.id}`;

  async function handleSubmit(event) {
    event.preventDefault();
    if (busy || !member?.consent_granted) return;

    const trimmedReason = reason.trim();
    if (!trimmedReason) {
      setError('Vui lòng nhập mục đích hoặc triệu chứng chính trước khi tạo nháp.');
      return;
    }
    if (!confirmed) {
      setError(`Vui lòng xác nhận đã chọn đúng ${member.name}.`);
      return;
    }

    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      await runWithIdempotentIntent(intents, intentKey, {
        mutate: (operationId) =>
          api.tracking.createVisit({
            patientId: member.id,
            expectedPatientVersion: member.version,
            confirmed: true,
            reason: trimmedReason,
            questionnaireVersion: INTAKE_SCHEMA_VERSION,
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
      setError(err?.message || 'Chưa tạo được bản nháp ghi nhận tình trạng.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="in-form" onSubmit={handleSubmit} noValidate>
      <p className="fine-print">
        Dành cho lúc thành viên có triệu chứng: tạo bản nháp, điền thời điểm khởi phát &amp; bảng hỏi hô hấp dự thảo, kiểm tra lại trước khi xác nhận.
      </p>

      {error && (
        <ErrorBanner
          title={isConflict ? 'Thông tin thành viên vừa thay đổi (409)' : 'Chưa tạo được bản nháp'}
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
        label="Mục đích hoặc tình trạng ban đầu"
        hint="Ví dụ: Ho khan từ tối qua, theo dõi diễn biến khi nghỉ ngơi."
        renderControl={(props) => (
          <textarea
            {...props}
            name="reason"
            rows={3}
            maxLength={500}
            value={reason}
            onChange={(e) => {
              setReason(e.target.value);
              intents?.reset(intentKey);
            }}
            placeholder="Mô tả ngắn lý do lần theo dõi này…"
            disabled={busy}
            required
          />
        )}
      />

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
        loadingLabel="Đang tạo bản nháp…"
        disabled={!member.consent_granted}
      >
        Tạo bản nháp &amp; mở bảng hỏi <Icon name="arrow" size={16} />
      </Button>
    </form>
  );
}
