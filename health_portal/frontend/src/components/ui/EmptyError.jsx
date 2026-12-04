import Button from './Button.jsx';
import Icon from './Icon.jsx';

export function EmptyState({
  icon = 'file',
  title,
  description,
  actionLabel = '',
  onAction,
  className = '',
}) {
  return (
    <div className={['in-empty-state', className].filter(Boolean).join(' ')}>
      <span className="empty-icon">
        <Icon name={icon} size={24} />
      </span>
      <h3>{title}</h3>
      {description && <p>{description}</p>}
      {actionLabel && onAction && (
        <Button variant="outline" onClick={onAction}>
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

export function ErrorBanner({
  message,
  title = 'Chưa tải được dữ liệu',
  onRetry,
  retryLabel = 'Thử tải lại',
  onDismiss,
  className = '',
}) {
  if (!message) return null;
  return (
    <div className={['in-error-banner', className].filter(Boolean).join(' ')} role="alert">
      <div className="in-error-copy">
        <Icon name="alert" size={18} />
        <div>
          <strong>{title}</strong>
          <p>{message}</p>
        </div>
      </div>
      <div className="in-error-actions">
        {onRetry && (
          <Button variant="outline" onClick={onRetry}>
            {retryLabel}
          </Button>
        )}
        {onDismiss && (
          <button
            type="button"
            className="close-button"
            onClick={onDismiss}
            aria-label="Đóng thông báo lỗi"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
}
