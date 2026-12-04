import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Badge, Button, ErrorBanner, Field, Icon, Skeleton } from '../../components/ui/index.js';
import { useSession } from '../../hooks/useSession.js';
import { sanitizeReturnTo } from './permissions.js';

export default function LoginPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const {
    bootstrap,
    isAuthenticated,
    isRestoring,
    busy,
    error,
    networkNotice,
    sessionNotice,
    login,
    openDemo,
    retryBootstrap,
    dismissNetworkNotice,
  } = useSession();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [formError, setFormError] = useState('');

  const returnTo = sanitizeReturnTo(location.state?.from);

  useEffect(() => {
    if (isAuthenticated) {
      navigate(returnTo, { replace: true });
    }
  }, [isAuthenticated, navigate, returnTo]);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!username.trim()) {
      setFormError('Vui lòng nhập tên đăng nhập.');
      return;
    }
    if (!password) {
      setFormError('Vui lòng nhập mật khẩu.');
      return;
    }
    setFormError('');
    const result = await login({ login: username.trim(), password });
    if (result) {
      setPassword('');
    }
  }

  return (
    <div id="login-card" className="in-login-grid">
      <section className="in-panel">
        <div className="panel-head">
          <div>
            <h2>Đăng nhập không gian gia đình</h2>
            <p>Dùng tài khoản An Tâm để mở hồ sơ và lịch sử của gia đình bạn.</p>
          </div>
          <Badge tone={bootstrap?.login_ready ? 'techOk' : 'neutral'}>
            {bootstrap
              ? bootstrap.login_ready
                ? 'Sẵn sàng đăng nhập'
                : 'Môi trường minh họa'
              : 'Đang kiểm tra cấu hình'}
          </Badge>
        </div>

        <div className="in-form">
          {sessionNotice && (
            <div className="in-notice" role="status">
              <span>{sessionNotice}</span>
            </div>
          )}

          {networkNotice && (
            <ErrorBanner
              title="Kết nối tạm thời gián đoạn"
              message={networkNotice}
              onRetry={() => retryBootstrap?.()}
              onDismiss={dismissNetworkNotice}
            />
          )}

          {error && !networkNotice && (
            <ErrorBanner title="Chưa đăng nhập được" message={error} />
          )}

          {isRestoring && !bootstrap ? (
            <Skeleton rows={3} label="Đang tải trạng thái đăng nhập…" />
          ) : (
            <>
              {bootstrap?.login_ready ? (
                <form className="in-login-form" onSubmit={handleSubmit} noValidate>
                  <Field
                    label="Tên đăng nhập"
                    error={formError && !username.trim() ? formError : ''}
                    renderControl={(props) => (
                      <input
                        {...props}
                        name="login"
                        value={username}
                        onChange={(e) => {
                          setUsername(e.target.value);
                          setFormError('');
                        }}
                        autoComplete="username"
                        placeholder="Nhập tên tài khoản website"
                        disabled={busy}
                      />
                    )}
                  />
                  <Field
                    label="Mật khẩu"
                    error={formError && username.trim() && !password ? formError : ''}
                    renderControl={(props) => (
                      <input
                        {...props}
                        type="password"
                        name="password"
                        value={password}
                        onChange={(e) => {
                          setPassword(e.target.value);
                          setFormError('');
                        }}
                        autoComplete="current-password"
                        placeholder="Nhập mật khẩu"
                        disabled={busy}
                      />
                    )}
                  />
                  <Button type="submit" variant="dark" full loading={busy} loadingLabel="Đang đăng nhập…">
                    Đăng nhập tài khoản <Icon name="arrow" size={15} />
                  </Button>
                </form>
              ) : (
                <div className="in-login-note">
                  <p className="fine-print">
                    Bản minh họa dùng dữ liệu thử, không lưu vào hồ sơ thật. Dữ liệu thử sẽ mất khi kết thúc phiên.
                  </p>
                </div>
              )}

              <div className="in-login-divider">
                <span>Hoặc dùng dữ liệu minh họa tách biệt</span>
              </div>

              <Button
                variant={bootstrap?.login_ready ? 'outline' : 'dark'}
                full
                loading={busy}
                loadingLabel="Đang mở bản minh họa…"
                disabled={!bootstrap || busy}
                onClick={() => void openDemo()}
              >
                Mở bản minh họa gia đình
              </Button>
            </>
          )}
        </div>
      </section>

      <aside className="in-panel instruction">
        <Icon name="shield" size={28} />
        <h2>Hồ sơ gia đình của bạn</h2>
        <p>Đăng xuất sau khi dùng máy chung.</p>
      </aside>
    </div>
  );
}
