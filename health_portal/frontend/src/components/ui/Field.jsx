import { useId } from 'react';

export default function Field({
  id,
  label,
  optional = false,
  hint = '',
  error = '',
  children,
  renderControl,
  className = '',
}) {
  const autoId = useId();
  const controlId = id || autoId;
  const hintId = hint ? `${controlId}-hint` : '';
  const errorId = error ? `${controlId}-error` : '';
  const describedBy = [hintId, errorId].filter(Boolean).join(' ') || undefined;

  return (
    <div className={['in-field', error ? 'has-error' : '', className].filter(Boolean).join(' ')}>
      <label htmlFor={controlId} className="in-field-label">
        <span>
          {label}
          {optional && <span className="optional"> Tùy chọn</span>}
        </span>
      </label>
      {typeof renderControl === 'function'
        ? renderControl({
            id: controlId,
            'aria-describedby': describedBy,
            'aria-invalid': error ? 'true' : undefined,
          })
        : children}
      {hint && (
        <small id={hintId} className="fine-print">
          {hint}
        </small>
      )}
      {error && (
        <p id={errorId} role="alert" className="in-field-error">
          {error}
        </p>
      )}
    </div>
  );
}
