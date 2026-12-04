import { useOptionalSession } from '../hooks/useSession.js';
import { getRoleMeta } from '../features/auth/index.js';
import { Badge, Button } from '../components/ui/index.js';
import AppProviders from './providers.jsx';
import InfinityPreview from './InfinityPreview.jsx';

function StarterWorkspace() {
  const {
    bootstrap,
    session,
    siteId,
    sessionGeneration,
    hasCsrf,
    loading,
    busy,
    error,
    openDemo,
    logout,
    refreshSession,
  } = useOptionalSession();

  const roleMeta = getRoleMeta(session);

  return (
    <InfinityPreview
      connection={
        <div className="connection-panel">
          <p>Thông tin tài khoản hiện hành</p>
          <Badge tone={bootstrap?.login_ready ? 'techOk' : 'neutral'}>
            {bootstrap?.login_ready
              ? 'Sẵn sàng đăng nhập'
              : 'Môi trường minh họa'}
          </Badge>
          {loading && <p role="status">Đang kiểm tra dịch vụ…</p>}
          {error && <p role="alert">{error}</p>}
          {session ? (
            <>
              <h3>{session.demo ? 'Phiên minh họa đang mở' : 'Phiên gia đình đang mở'}</h3>
              <p>
                <span>{session.context?.login}</span> · <span>{session.context?.role}</span>
              </p>
              <div>
                <Badge tone={roleMeta.tone}>{roleMeta.label}</Badge>
              </div>
              <details><summary className="in-details-summary">Thông tin kỹ thuật</summary><small>
                Không gian: {siteId || '—'} · Thế hệ phiên #{sessionGeneration} ·{' '}
                {hasCsrf ? 'CSRF sẵn sàng' : 'Chưa có CSRF'}
              </small></details>
              <Button
                variant="outline"
                full
                onClick={() => void refreshSession()}
                disabled={busy}
              >
                Kiểm tra lại phiên
              </Button>
              <Button
                variant="outline"
                full
                onClick={() => void logout()}
                disabled={busy}
              >
                {busy
                  ? 'Đang xử lý…'
                  : session.demo
                    ? 'Đăng xuất minh họa'
                    : 'Đăng xuất'}
              </Button>
            </>
          ) : (
            <Button
              variant="dark"
              full
              onClick={() => void openDemo()}
              disabled={busy || !bootstrap}
            >
              {busy ? 'Đang mở bản minh họa…' : 'Mở bản minh họa gia đình'}
            </Button>
          )}
          
        </div>
      }
    />
  );
}

export default function App() {
  const existingSession = useOptionalSession();
  if (existingSession) {
    return <StarterWorkspace />;
  }
  return (
    <AppProviders>
      <StarterWorkspace />
    </AppProviders>
  );
}
