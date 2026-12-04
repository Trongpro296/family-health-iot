export default function Pagination({
  page = 1,
  pageSize = 5,
  total = 0,
  onPageChange,
  itemLabel = 'kết quả',
}) {
  const safeTotal = Math.max(0, Number(total) || 0);
  const pageCount = Math.max(1, Math.ceil(safeTotal / pageSize));
  const currentPage = Math.min(Math.max(1, Number(page) || 1), pageCount);
  const start = safeTotal === 0 ? 0 : (currentPage - 1) * pageSize + 1;
  const end = Math.min(currentPage * pageSize, safeTotal);

  const pages = [];
  for (let p = 1; p <= pageCount; p += 1) {
    pages.push(p);
  }

  return (
    <div className="table-footer">
      <span>
        {safeTotal === 0 ? `0 ${itemLabel}` : `${start}–${end} / ${safeTotal} ${itemLabel}`}
      </span>
      <nav className="pagination" aria-label="Phân trang">
        <button
          type="button"
          onClick={() => onPageChange?.(currentPage - 1)}
          disabled={currentPage <= 1 || !onPageChange}
          aria-label="Trang trước"
        >
          Trước
        </button>
        {pages.map((p) => (
          <button
            key={p}
            type="button"
            className={p === currentPage ? 'current' : undefined}
            aria-current={p === currentPage ? 'page' : undefined}
            aria-label={`Trang ${p}`}
            onClick={() => onPageChange?.(p)}
            disabled={!onPageChange && p !== currentPage}
          >
            {p}
          </button>
        ))}
        <button
          type="button"
          onClick={() => onPageChange?.(currentPage + 1)}
          disabled={currentPage >= pageCount || !onPageChange}
          aria-label="Trang sau"
        >
          Sau
        </button>
      </nav>
    </div>
  );
}
