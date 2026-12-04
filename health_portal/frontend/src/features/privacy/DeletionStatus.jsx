import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '../../app/queryClient.js';
import { Badge, Button, ErrorBanner, Skeleton } from '../../components/ui/index.js';

const STATES = { pending: 'Đang chờ xử lý', running: 'Đang xử lý', done: 'Đã hoàn tất xử lý', failed: 'Xử lý chưa thành công', stale: 'Cần đối soát', retry: 'Chờ thử xử lý lại', blocked: 'Đang bị chặn', waiting_reconciliation: 'Chờ đối soát thiết bị' };

export default function DeletionStatus({ jobId, api, sessionGeneration, siteId, onBack }) {
  const query = useQuery({
    queryKey: queryKeys.deletionStatus(sessionGeneration, siteId, jobId),
    queryFn: ({ signal }) => api.privacy.getDeletionStatus(jobId, { signal }),
    enabled: Boolean(jobId && api),
  });
  const job = query.data?.job;
  return <section className="in-panel" aria-label="Trạng thái xử lý xóa dữ liệu">
    <div className="panel-head"><div><h2>Trạng thái yêu cầu xóa</h2><p>Mã công việc: <code className="in-wrap-anywhere">{jobId}</code></p></div><Button variant="outline" onClick={() => void query.refetch()}>Kiểm tra trạng thái</Button></div>
    <div className="in-showcase-pad">
      {query.isLoading && <Skeleton rows={3} />}
      {query.error && <ErrorBanner message={query.error.message} onRetry={() => void query.refetch()} />}
      {job && <><Badge tone={job.state === 'done' ? 'techOk' : 'warning'}>{STATES[job.state] || `Trạng thái: ${job.state}`}</Badge>
        {job.patient_id && <p>Mã hồ sơ của công việc: <code className="in-wrap-anywhere">{job.patient_id}</code></p>}
        <p>{job.state === 'done' ? 'Máy chủ xác nhận công việc đã hoàn tất. Các bản tải về trước đó nằm ngoài khả năng thu hồi của ứng dụng.' : 'Đã tạo công việc xử lý; chưa có xác nhận dữ liệu đã được xóa hoàn tất.'}</p>
        {job.error_code && <p>Mã cần kiểm tra: <code>{job.error_code}</code></p>}</>}
      {query.data?.lifecycle_enabled === false && <p role="status" className="in-notice">Bộ xử lý vòng đời dữ liệu đang tắt. Công việc có thể tiếp tục chờ; trang này không tự bật bộ xử lý.</p>}
      {query.data?.lifecycle_enabled === true && <p className="fine-print">Bộ xử lý vòng đời dữ liệu đang bật. Hãy kiểm tra trạng thái để xác nhận kết quả thực tế.</p>}
      <Button variant="outline" onClick={onBack}>Quay lại Dữ liệu & quyền</Button>
    </div>
  </section>;
}
