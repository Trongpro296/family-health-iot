import { useState } from 'react';
import { ApiError, runWithIdempotentIntent } from '../../api/index.js';
import {
  Badge,
  Button,
  Dialog,
  ErrorBanner,
  Field,
  Icon,
  Skeleton,
} from '../../components/ui/index.js';
import {
  SCOPE_REASON_LABELS,
  buildOnsetPayload,
  formatAnswerSummary,
  formatOnsetLabel,
  isQuestionVisible,
  parseOnsetToForm,
  pruneDraftAnswers,
  todayVnDate,
} from './trackingUtils.js';

function createInitialDraft(visit) {
  const onsetForm = parseOnsetToForm(visit?.onset);
  return {
    reason: visit?.reason || '',
    onsetMode: onsetForm.onsetMode,
    onsetDate: onsetForm.onsetDate,
    onsetInstant: onsetForm.onsetInstant,
    notes: visit?.notes || '',
    answers: JSON.parse(JSON.stringify(visit?.answers || {})),
    dirty: false,
  };
}

function QuestionControl({ question, answer, onChange, onClear, disabled }) {
  const reqTag = question.required ? 'Bắt buộc' : 'Tùy chọn';
  if (question.kind === 'tri_state') {
    const cur =
      answer?.type === 'boolean'
        ? answer.value
          ? 'yes'
          : 'no'
        : answer?.type === 'unknown'
          ? 'unknown'
          : '';
    return (
      <fieldset className="in-q-card">
        <legend>
          {question.label}{' '}
          <Badge tone={question.required ? 'warning' : 'neutral'}>{reqTag}</Badge>
        </legend>
        {question.help && <p className="fine-print">{question.help}</p>}
        <div className="in-tri-group" role="group" aria-label={question.label}>
          {[
            ['yes', 'Có'],
            ['no', 'Không'],
            ['unknown', 'Chưa rõ'],
          ].map(([code, label]) => (
            <button
              key={code}
              type="button"
              className={`in-tri-btn ${cur === code ? `is-active is-${code}` : ''}`}
              aria-pressed={cur === code}
              disabled={disabled}
              onClick={() =>
                onChange(
                  code === 'unknown'
                    ? { type: 'unknown', value: null }
                    : { type: 'boolean', value: code === 'yes' },
                )
              }
            >
              {label}
            </button>
          ))}
          {cur && (
            <Button variant="text" disabled={disabled} onClick={() => onClear()}>
              Bỏ chọn
            </Button>
          )}
        </div>
      </fieldset>
    );
  }

  if (question.kind === 'choice') {
    const val =
      answer?.type === 'unknown'
        ? 'unknown'
        : answer?.type === 'choice'
          ? answer.value
          : '';
    return (
      <div className="in-q-card">
        <Field
          label={`${question.label} (${reqTag})`}
          hint={question.help || ''}
          renderControl={(props) => (
            <select
              {...props}
              value={val}
              disabled={disabled}
              onChange={(e) => {
                const chosen = e.target.value;
                if (!chosen) {
                  onClear();
                } else if (chosen === 'unknown') {
                  onChange({ type: 'unknown', value: null });
                } else {
                  onChange({ type: 'choice', value: chosen });
                }
              }}
            >
              <option value="">-- Chưa trả lời / Chọn --</option>
              {(question.options || []).map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          )}
        />
      </div>
    );
  }

  if (question.kind === 'text') {
    const txt = answer?.type === 'text' ? answer.value : '';
    return (
      <div className="in-q-card">
        <Field
          label={`${question.label} (${reqTag})`}
          hint={question.help || ''}
          renderControl={(props) => (
            <input
              {...props}
              value={txt}
              maxLength={question.max_length || 300}
              disabled={disabled}
              placeholder="Nhập thông tin ghi nhận (nếu có)"
              onChange={(e) => {
                const v = e.target.value;
                if (!v.trim()) {
                  onClear();
                } else {
                  onChange({ type: 'text', value: v });
                }
              }}
            />
          )}
        />
      </div>
    );
  }

  return (
    <div className="in-q-card">
      <p className="fine-print">
        Câu hỏi <code>{question.id}</code> (kiểu <code>{question.kind}</code>) chưa được hỗ trợ chỉnh sửa ở phiên bản này.
      </p>
    </div>
  );
}

export default function IntakeEditor({
  member,
  visit,
  evaluation,
  questionnaire,
  questionnaireLoading = false,
  questionnaireError = '',
  api,
  intents,
  onVisitUpdated,
  onReloadVisit,
  onRetryQuestionnaire,
}) {
  const [step, setStep] = useState('edit');
  const [syncedVersion, setSyncedVersion] = useState(visit.version);
  const [draft, setDraft] = useState(() => createInitialDraft(visit));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [isConflict, setIsConflict] = useState(false);
  const [cancelOpen, setCancelOpen] = useState(false);

  if (!draft.dirty && visit.version !== syncedVersion) {
    setSyncedVersion(visit.version);
    setDraft(createInitialDraft(visit));
  }

  const questions = questionnaire?.questions || [];
  const sections = questionnaire?.sections || [];
  const saveIntentKey = `visit:save:${visit._id}`;
  const submitIntentKey = `visit:submit:${visit._id}`;

  const visibleQuestions = questions.filter((q) => isQuestionVisible(q, draft.answers));

  function updateDraftFields(updater) {
    setDraft((prev) => {
      const next = typeof updater === 'function' ? updater(prev) : { ...prev, ...updater };
      const pruned = pruneDraftAnswers(questions, next.answers);
      return { ...next, answers: pruned, dirty: true };
    });
    intents?.reset(saveIntentKey);
    intents?.reset(submitIntentKey);
  }

  async function saveDraftToServer() {
    if (draft.dirty && visit.version !== syncedVersion) {
      throw new ApiError({ kind: 'conflict', status: 409, code: 'version_conflict', message: 'Lượt theo dõi đã có bản cập nhật mới. Nội dung đang nhập vẫn được giữ; sao chép phần muốn giữ trước khi tải lại lượt mới nhất.' });
    }
    const trimmedReason = draft.reason.trim();
    if (!trimmedReason) {
      throw new Error('Vui lòng nhập mục đích theo dõi trước khi lưu.');
    }
    const onsetRes = buildOnsetPayload({
      onsetMode: draft.onsetMode,
      onsetDate: draft.onsetDate,
      onsetInstant: draft.onsetInstant,
    });
    if (!onsetRes.valid) {
      throw new Error(onsetRes.error);
    }

    const prunedAnswers = pruneDraftAnswers(questions, draft.answers);
    let savedResponse = null;
    await runWithIdempotentIntent(intents, saveIntentKey, {
      mutate: (operationId) =>
        api.tracking.updateVisit(visit._id, {
          expectedVersion: syncedVersion,
          operationId,
          reason: trimmedReason,
          onset: onsetRes.onset,
          notes: draft.notes,
          answers: prunedAnswers,
        }),
      reload: async (res) => {
        savedResponse = res;
        await onVisitUpdated?.(res, 'Đã lưu bản nháp.');
      },
    });
    if (savedResponse?.visit) {
      setDraft(createInitialDraft(savedResponse.visit));
    }
    return savedResponse;
  }

  async function handleSaveDraft() {
    if (busy) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      await saveDraftToServer();
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) setIsConflict(true);
      setError(err?.message || 'Chưa lưu được bản nháp.');
    } finally {
      setBusy(false);
    }
  }

  async function handleGoToReview() {
    if (busy) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      if (draft.dirty || !evaluation) {
        await saveDraftToServer();
      }
      setStep('review');
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) setIsConflict(true);
      setError(err?.message || 'Chưa lưu được nháp trước khi kiểm tra lại.');
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmitVisit() {
    if (busy || !evaluation?.ready_to_submit) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      await runWithIdempotentIntent(intents, submitIntentKey, {
        mutate: (operationId) =>
          api.tracking.submitVisit(visit._id, {
            expectedVersion: visit.version,
            operationId,
          }),
        reload: async (res) => {
          await onVisitUpdated?.(res, 'Đã xác nhận thông tin lần theo dõi.');
        },
      });
    } catch (err) {
      if (err instanceof ApiError && err.isConflict) setIsConflict(true);
      setError(err?.message || 'Chưa xác nhận được lần theo dõi.');
    } finally {
      setBusy(false);
    }
  }

  async function handleReloadLatest() {
    if (!onReloadVisit || busy) return;
    setBusy(true);
    try {
      const refreshed = await onReloadVisit();
      const latestVisit = refreshed?.data?.visit || refreshed?.visit;
      if (latestVisit) {
        setSyncedVersion(latestVisit.version);
        setDraft(createInitialDraft(latestVisit));
      }
      setError('');
      setIsConflict(false);
    } catch (err) {
      setError(err?.message || 'Chưa tải lại được lượt mới nhất. Nội dung đang nhập vẫn được giữ.');
    } finally {
      setBusy(false);
    }
  }

  async function handleConfirmCancel() {
    if (busy) return;
    setError('');
    setIsConflict(false);
    setBusy(true);
    try {
      const res = await api.tracking.cancelVisit(visit._id, {
        expectedVersion: visit.version,
      });
      setCancelOpen(false);
      await onVisitUpdated?.(res, 'Đã hủy lần theo dõi nháp.');
    } catch (err) {
      setCancelOpen(false);
      if (err instanceof ApiError && err.isConflict) setIsConflict(true);
      setError(err?.message || 'Chưa hủy được bản nháp.');
    } finally {
      setBusy(false);
    }
  }

  if (step === 'review') {
    const missing = evaluation?.missing_required || [];
    const ready = Boolean(evaluation?.ready_to_submit);

    return (
      <section className="in-panel" aria-label="Kiểm tra lại thông tin trước khi xác nhận">
        <div className="panel-head">
          <div>
            <span className="in-strip-eyebrow">Bước 2 / Kiểm tra lại trước xác nhận</span>
            <h2>Rà soát khai báo tình trạng</h2>
            <p>
              {member.name} · {member.birth}
            </p>
          </div>
          <Badge tone={ready ? 'techOk' : 'warning'}>
            {ready ? 'Đủ điều kiện xác nhận' : `Thiếu ${missing.length} câu bắt buộc`}
          </Badge>
        </div>

        <div className="in-form">
          {error && (
            <ErrorBanner
              title={isConflict ? 'Xung đột phiên bản lượt theo dõi (409)' : 'Chưa xác nhận được'}
              message={error}
              retryLabel={isConflict && onReloadVisit ? 'Tải lại lượt mới nhất' : undefined}
              onRetry={isConflict && onReloadVisit ? () => void handleReloadLatest() : undefined}
            />
          )}

          <dl className="in-review-meta">
            <dt>Phiên bản bảng hỏi</dt>
            <dd>
              <code>{visit.questionnaire_version}</code>
            </dd>
            <dt>Mục đích theo dõi</dt>
            <dd>{visit.reason}</dd>
            <dt>Thời điểm khởi phát</dt>
            <dd>{formatOnsetLabel(visit.onset)}</dd>
            <dt>Ghi chú thêm</dt>
            <dd>{visit.notes ? visit.notes : 'Không có ghi chú'}</dd>
          </dl>

          {evaluation && !evaluation.in_scope && (
            <div className="in-notice" role="status">
              <span>
                Phạm vi ghi nhận:{' '}
                {(evaluation.out_of_scope_reasons || [])
                  .map((r) => SCOPE_REASON_LABELS[r] || r)
                  .join(' · ')}. Hệ thống vẫn cho phép lưu và đo theo chế độ ghi nhận thông tin.
              </span>
            </div>
          )}

          {!ready && (
            <div className="in-error-banner" role="alert">
              <div className="in-error-copy">
                <Icon name="alert" size={18} />
                <div>
                  <strong>Còn {missing.length} câu bắt buộc chưa trả lời</strong>
                  <ul>
                    {missing.map((m, idx) => {
                      const key = typeof m === 'string' ? m : m?.id || idx;
                      const label = typeof m === 'string' ? m : m?.label || m?.id;
                      return <li key={key}>{label}</li>;
                    })}
                  </ul>
                  <p>Nếu thành viên không biết, hãy quay lại chỉnh sửa và chọn Chưa rõ.</p>
                </div>
              </div>
            </div>
          )}

          <h3>Tóm tắt câu trả lời hiện hành</h3>
          <div className="in-answer-summary">
            {visibleQuestions.map((q) => {
              const summary = formatAnswerSummary(q, visit.answers?.[q.id]);
              return (
                <div key={q.id} className="in-answer-row">
                  <span>{q.label}</span>
                  <Badge tone={summary.tone}>{summary.label}</Badge>
                </div>
              );
            })}
          </div>

          <div className="in-showcase-row">
            <Button variant="outline" onClick={() => setStep('edit')} disabled={busy}>
              ← Quay lại chỉnh sửa
            </Button>
            <Button
              variant="dark"
              onClick={() => void handleSubmitVisit()}
              disabled={!ready}
              loading={busy}
              loadingLabel="Đang xác nhận…"
            >
              Xác nhận thông tin &amp; tiếp tục <Icon name="arrow" size={16} />
            </Button>
            <Button variant="text" onClick={() => setCancelOpen(true)} disabled={busy}>
              Hủy bản nháp
            </Button>
          </div>
        </div>

        <Dialog
          open={cancelOpen}
          title="Hủy lần theo dõi nháp?"
          onClose={() => setCancelOpen(false)}
        >
          <div className="dialog-copy">
            <p>
              Lượt nháp này sẽ chuyển sang trạng thái Đã hủy và vẫn lưu lịch sử đối chiếu.
            </p>
            <div className="in-showcase-row">
              <Button variant="outline" onClick={() => setCancelOpen(false)} disabled={busy}>
                Giữ lại nháp
              </Button>
              <Button variant="danger" onClick={() => void handleConfirmCancel()} loading={busy}>
                Xác nhận hủy nháp
              </Button>
            </div>
          </div>
        </Dialog>
      </section>
    );
  }

  return (
    <section className="in-panel" aria-label="Ghi nhận tình trạng trước đo">
      <div className="panel-head">
        <div>
          <span className="in-strip-eyebrow">
            Bước 1 / {visit.review_mode === 'demo_only' ? 'Minh họa tình trạng' : 'Ghi nhận tình trạng'}
          </span>
          <h2>Ghi nhận triệu chứng &amp; bảng hỏi</h2>
        </div>
        {draft.dirty && <Badge tone="warning">Chưa lưu thay đổi</Badge>}
      </div>

      <div className="in-form">
        {questionnaire?.disclaimer && (
          <div className="in-login-note">
            <p className="fine-print">{questionnaire.disclaimer}</p>
          </div>
        )}

        {error && (
          <ErrorBanner
            title={isConflict ? 'Xung đột phiên bản nháp (409)' : 'Chưa lưu được nháp'}
            message={error}
            retryLabel={isConflict && onReloadVisit ? 'Tải lại nháp mới nhất' : undefined}
            onRetry={isConflict && onReloadVisit ? () => void handleReloadLatest() : undefined}
          />
        )}

        <Field
          label="Mục đích theo dõi"
          renderControl={(props) => (
            <textarea
              {...props}
              name="reason"
              rows={2}
              maxLength={500}
              value={draft.reason}
              onChange={(e) => updateDraftFields({ reason: e.target.value })}
              disabled={busy}
              required
            />
          )}
        />

        <div className="in-onset-grid">
          <Field
            label="Thời điểm bắt đầu triệu chứng"
            renderControl={(props) => (
              <select
                {...props}
                name="onset_mode"
                value={draft.onsetMode}
                onChange={(e) => updateDraftFields({ onsetMode: e.target.value })}
                disabled={busy}
              >
                <option value="unknown">Chưa rõ / không nhớ</option>
                <option value="date">Biết ngày bắt đầu</option>
                <option value="instant">Biết ngày &amp; giờ (UTC+7)</option>
              </select>
            )}
          />

          {draft.onsetMode === 'date' && (
            <Field
              label="Ngày bắt đầu"
              renderControl={(props) => (
                <input
                  {...props}
                  type="date"
                  name="onset_date"
                  max={todayVnDate()}
                  value={draft.onsetDate}
                  onChange={(e) => updateDraftFields({ onsetDate: e.target.value })}
                  disabled={busy}
                />
              )}
            />
          )}

          {draft.onsetMode === 'instant' && (
            <Field
              label="Ngày &amp; giờ bắt đầu (UTC+7)"
              renderControl={(props) => (
                <input
                  {...props}
                  type="datetime-local"
                  name="onset_instant"
                  value={draft.onsetInstant}
                  onChange={(e) => updateDraftFields({ onsetInstant: e.target.value })}
                  disabled={busy}
                />
              )}
            />
          )}
        </div>

        <Field
          label="Ghi chú thêm"
          optional
          renderControl={(props) => (
            <textarea
              {...props}
              name="notes"
              rows={2}
              maxLength={2000}
              value={draft.notes}
              onChange={(e) => updateDraftFields({ notes: e.target.value })}
              placeholder="Hoàn cảnh đo hoặc lưu ý bổ sung..."
              disabled={busy}
            />
          )}
        />

        {questionnaireLoading ? (
          <Skeleton rows={4} label="Đang tải bảng hỏi…" />
        ) : questionnaireError ? (
          <ErrorBanner message={questionnaireError} onRetry={onRetryQuestionnaire} />
        ) : (
          sections.map((sec) => {
            const secQuestions = visibleQuestions.filter((q) => q.section === sec.id);
            if (secQuestions.length === 0) return null;
            return (
              <div key={sec.id} className="in-q-section">
                <h3>{sec.title}</h3>
                {sec.description && <p className="fine-print">{sec.description}</p>}
                {secQuestions.map((q) => (
                  <QuestionControl
                    key={q.id}
                    question={q}
                    answer={draft.answers[q.id]}
                    disabled={busy}
                    onChange={(ansVal) =>
                      updateDraftFields((prev) => ({
                        ...prev,
                        answers: { ...prev.answers, [q.id]: ansVal },
                      }))
                    }
                    onClear={() =>
                      updateDraftFields((prev) => {
                        const copy = { ...prev.answers };
                        delete copy[q.id];
                        return { ...prev, answers: copy };
                      })
                    }
                  />
                ))}
              </div>
            );
          })
        )}

        <div className="in-showcase-row">
          <Button
            variant="outline"
            onClick={() => void handleSaveDraft()}
            loading={busy}
            loadingLabel="Đang lưu…"
          >
            Lưu nháp
          </Button>
          <Button variant="dark" onClick={() => void handleGoToReview()} disabled={busy}>
            Kiểm tra lại thông tin <Icon name="arrow" size={16} />
          </Button>
          <Button variant="text" onClick={() => setCancelOpen(true)} disabled={busy}>
            Hủy lần theo dõi nháp
          </Button>
        </div>
      </div>

      <Dialog
        open={cancelOpen}
        title="Hủy lần theo dõi nháp?"
        onClose={() => setCancelOpen(false)}
      >
        <div className="dialog-copy">
          <p>
            Lượt nháp này sẽ chuyển sang trạng thái Đã hủy.
          </p>
          <div className="in-showcase-row">
            <Button variant="outline" onClick={() => setCancelOpen(false)} disabled={busy}>
              Giữ lại nháp
            </Button>
            <Button variant="danger" onClick={() => void handleConfirmCancel()} loading={busy}>
              Xác nhận hủy nháp
            </Button>
          </div>
        </div>
      </Dialog>
    </section>
  );
}
