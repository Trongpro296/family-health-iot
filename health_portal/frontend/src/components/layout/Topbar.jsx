import Icon from '../ui/Icon.jsx';

export default function Topbar({
  accountSubtitle,
  menuOpen = false,
  menuToggleRef,
  onNavigateHome,
  onOpenSession,
  onToggleMenu,
}) {
  return (
    <header className="in-header">
      <a
        className="in-brand"
        href="/overview"
        onClick={(event) => {
          event.preventDefault();
          onNavigateHome?.();
        }}
      >
        <span className="in-wordmark">
          AN TÂM<span className="brand-period">.</span>
        </span>
        <span>FAMILY HEALTH</span>
      </a>
      <div className="header-end">
        <button type="button" className="account-button" aria-label={`Tài khoản: ${accountSubtitle}`} onClick={onOpenSession}>
          <span className="account-avatar">AT</span>
          <span className="in-wrap-anywhere">{accountSubtitle}</span>
        </button>
        <button
          ref={menuToggleRef}
          type="button"
          className="mobile-toggle"
          aria-label={menuOpen ? 'Đóng menu' : 'Mở menu'}
          aria-expanded={menuOpen}
          aria-controls="main-sidebar-nav"
          onClick={onToggleMenu}
        >
          <Icon name="menu" />
        </button>
      </div>
    </header>
  );
}
