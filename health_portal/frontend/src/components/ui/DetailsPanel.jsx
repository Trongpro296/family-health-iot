import Icon from './Icon.jsx';

export default function DetailsPanel({
  summary = 'Chi tiết kỹ thuật & biểu đồ tín hiệu',
  defaultOpen = false,
  open,
  onToggle,
  badge = null,
  className = '',
  children,
}) {
  const controlled = open !== undefined;
  return (
    <details
      className={['in-details', className].filter(Boolean).join(' ')}
      open={controlled ? open : defaultOpen || undefined}
      onToggle={(event) => {
        if (onToggle) {
          onToggle(event.currentTarget.open);
        }
      }}
    >
      <summary className="in-details-summary">
        <span className="in-details-title">
          <Icon name="chevron" size={16} className="in-details-chevron" />
          <span>{summary}</span>
        </span>
        {badge}
      </summary>
      <div className="in-details-body">{children}</div>
    </details>
  );
}
