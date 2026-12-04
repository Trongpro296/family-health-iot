import { Navigate, useLocation } from 'react-router-dom';
import { Button, EmptyState, Skeleton } from '../../components/ui/index.js';
import { useSession } from '../../hooks/useSession.js';
import { getRoleMeta } from './permissions.js';

export default function ProtectedRoute({ requiredRole = '', children }) {
  const { isAuthenticated, isRestoring, session } = useSession();
  const location = useLocation();

  if (isRestoring) {
    return (
      <section className="in-panel" aria-live="polite">
        <div className="panel-head">
          <h2>Đang kiểm tra phiên làm việc…</h2>
        </div>
        <div className="in-showcase-pad">
          <Skeleton rows={3} label="Đang khôi phục phiên HttpOnly…" />
        </div>
      </section>
    );
  }

  if (!isAuthenticated) {
    const requestedPath = `${location.pathname || '/overview'}${location.search || ''}`;
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: requestedPath === '/' ? '/overview' : requestedPath }}
      />
    );
  }

  if (requiredRole === 'admin' && !getRoleMeta(session).isAdmin) {
    return (
      <section className="in-panel narrow">
        <EmptyState
          icon="shield"
          title="Chức năng vượt phạm vi quyền hiện tại"
          description="Tài khoản operator chỉ xem hồ sơ và gửi yêu cầu; phê duyệt xóa thuộc quyền admin trong không gian này."
          actionLabel="Về Tổng quan"
          onAction={() => window.history.back()}
        />
        <div className="in-showcase-pad">
          <Button variant="outline" onClick={() => window.history.back()}>
            Quay lại trang trước
          </Button>
        </div>
      </section>
    );
  }

  return children;
}
