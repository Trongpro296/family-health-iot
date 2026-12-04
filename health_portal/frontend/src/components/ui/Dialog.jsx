import { useEffect, useId, useRef } from 'react';

import { activateModalFocus } from './modalFocus.js';

export default function Dialog({
  open,
  title,
  ariaLabel,
  onClose,
  closeOnBackdrop = true,
  children,
}) {
  const panelRef = useRef(null);
  const onCloseRef = useRef(onClose);
  const headingId = useId();

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  useEffect(() => {
    if (!open) return undefined;
    return activateModalFocus(panelRef.current, () => onCloseRef.current?.());
  }, [open]);

  if (!open) return null;

  return (
    <div
      className="modal-backdrop"
      onClick={(event) => {
        if (closeOnBackdrop && event.target === event.currentTarget) {
          onClose?.();
        }
      }}
    >
      <section
        ref={panelRef}
        className="in-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby={title ? headingId : undefined}
        aria-label={!title ? ariaLabel || 'Hộp thoại' : undefined}
        tabIndex={-1}
      >
        <div className="panel-head">
          <h2 id={headingId}>{title}</h2>
          <button
            type="button"
            className="close-button"
            onClick={() => onClose?.()}
            aria-label="Đóng"
          >
            ×
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}
