import { useEffect, useRef, useState } from 'react';
import Button from '../ui/Button.jsx';
import { ErrorBanner } from '../ui/EmptyError.jsx';
import Icon from '../ui/Icon.jsx';
import SelectedMemberStrip from '../ui/SelectedMemberStrip.jsx';
import Sidebar from './Sidebar.jsx';
import Topbar from './Topbar.jsx';
import { ROUTE_TITLES } from './navigationConfig.js';

export default function AppShell({
  activeSection = 'overview',
  pageTitle,
  pageDescription,
  headerAction,
  accountSubtitle,
  demoBannerText = '',
  isAuthenticated = false,
  busy = false,
  selectedMember = null,
  showMemberStrip = false,
  onChangeMember,
  statusBanner = '',
  onDismissStatusBanner,
  notice = '',
  onDismissNotice,
  onNavigate,
  onOpenSession,
  onOpenLogin,
  onLogout,
  onOpenComponents,
  connectionStatus,
  children,
}) {
  const [menuOpen, setMenuOpen] = useState(false);
  const menuToggleRef = useRef(null);
  const headingRef = useRef(null);
  const previousSection = useRef(activeSection);
  useEffect(() => {
    if (previousSection.current !== activeSection) headingRef.current?.focus();
    previousSection.current = activeSection;
  }, [activeSection]);

  const sectionTitle = pageTitle || ROUTE_TITLES[activeSection] || 'Tổng quan';

  const handleSelectSection = (key) => {
    setMenuOpen(false);
    onNavigate?.(key);
  };

  return (
    <div className="in-app">
      <a href="#content" className="in-skip">
        Đến nội dung chính
      </a>
      <Topbar
        accountSubtitle={accountSubtitle}
        menuOpen={menuOpen}
        menuToggleRef={menuToggleRef}
        onNavigateHome={() => handleSelectSection(isAuthenticated ? 'overview' : 'login')}
        onOpenSession={onOpenSession}
        onToggleMenu={() => setMenuOpen((prev) => !prev)}
      />
      <div className="in-shell-body">
        <Sidebar
          activeSection={activeSection}
          menuOpen={menuOpen}
          menuToggleRef={menuToggleRef}
          onCloseMenu={() => setMenuOpen(false)}
          onSelectSection={handleSelectSection}
          isAuthenticated={isAuthenticated}
          busy={busy}
          onLogout={onLogout}
          onOpenLogin={onOpenLogin || (() => handleSelectSection('login'))}
        />
        <main id="content" className="in-main" tabIndex={-1}>
          <div className="page-heading">
            <div>
              <h1 ref={headingRef} tabIndex={-1}>{activeSection === 'overview' ? 'Tổng quan gia đình' : sectionTitle}</h1>
              {pageDescription && <p className="in-wrap-anywhere">{pageDescription}</p>}
            </div>
            {headerAction !== undefined ? (
              headerAction
            ) : (
              <Button variant="dark" onClick={() => handleSelectSection('tracking')}>
                <Icon name="plus" size={16} /> Lần theo dõi mới
              </Button>
            )}
          </div>

          {demoBannerText && (
            <div className="in-demo-banner" role="status">
              <span>{demoBannerText}</span>
            </div>
          )}

          {showMemberStrip && isAuthenticated && (
            <SelectedMemberStrip
              member={selectedMember}
              onChangeMember={onChangeMember}
            />
          )}

          {statusBanner && (
            <ErrorBanner
              title="Cảnh báo kết nối"
              message={statusBanner}
              onDismiss={onDismissStatusBanner}
            />
          )}

          {notice && (
            <div className="in-notice" role="status" aria-live="polite">
              <span>{notice}</span>
              {onDismissNotice && (
                <button
                  type="button"
                  onClick={onDismissNotice}
                  aria-label="Đóng thông báo"
                >
                  ×
                </button>
              )}
            </div>
          )}

          {connectionStatus}
          {children}

          {onOpenComponents && (
            <div className="in-dev-tools">
                <button
                  type="button"
                  className="text-button"
                  onClick={() => handleSelectSection('components')}
                >
                  Component mẫu
                </button>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
