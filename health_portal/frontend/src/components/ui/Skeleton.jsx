export function SkeletonLine({ width = '100%', height = 14 }) {
  return (
    <span
      className="skeleton-block"
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}

export default function Skeleton({
  rows = 3,
  label = 'Đang tải nội dung…',
  className = '',
}) {
  return (
    <div
      className={['in-skeleton-panel', className].filter(Boolean).join(' ')}
      role="status"
      aria-live="polite"
      aria-busy="true"
    >
      <span className="in-sr-only">{label}</span>
      {Array.from({ length: rows }, (_, i) => (
        <SkeletonLine
          key={i}
          width={i === 0 ? '48%' : i % 2 === 1 ? '92%' : '76%'}
          height={i === 0 ? 18 : 13}
        />
      ))}
    </div>
  );
}
