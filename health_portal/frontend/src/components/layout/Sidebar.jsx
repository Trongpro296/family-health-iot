import { useEffect, useRef } from 'react';
import { activateModalFocus } from '../ui/modalFocus.js';
import Button from '../ui/Button.jsx';
import Icon from '../ui/Icon.jsx';
import { NAVIGATION_ITEMS } from './navigationConfig.js';

export default function Sidebar({
  activeSection,
  menuOpen = false,
  menuToggleRef,
  onCloseMenu,
  onSelectSection,
  isAuthenticated = false,
  busy = false,
  onLogout,
  onOpenLogin,
}) {
  const sidebarRef = useRef(null);
  const closeRef = useRef(onCloseMenu);
  useEffect(() => { closeRef.current = onCloseMenu; }, [onCloseMenu]);
  useEffect(() => {
    if (!menuOpen) return undefined;
    return activateModalFocus(sidebarRef.current, () => closeRef.current?.(), menuToggleRef?.current);
  }, [menuOpen, menuToggleRef]);

  return (
    <>
      {menuOpen && (
        <div
          className="in-sidebar-backdrop"
          data-modal-backdrop
          aria-hidden="true"
          onClick={() => {
            onCloseMenu?.();
            menuToggleRef?.current?.focus();
          }}
        />
      )}
      <aside
        ref={sidebarRef}
        id="main-sidebar-nav"
        role={menuOpen ? 'dialog' : undefined}
        aria-modal={menuOpen ? true : undefined}
        tabIndex={-1}
        className={`in-sidebar ${menuOpen ? 'is-open' : ''}`}
        aria-label="Thanh điều hướng không gian gia đình"
      >
        {menuOpen && <button type="button" className="in-drawer-close" onClick={onCloseMenu}>Đóng menu ×</button>}
        <nav aria-label="Điều hướng chính">
          {NAVIGATION_ITEMS.map((item) => {
            const active = activeSection === item.key;
            return (
              <button
                key={item.key}
                type="button"
                className={`nav-item ${active ? 'active' : ''}`}
                onClick={() => onSelectSection?.(item.key)}
                aria-current={active ? 'page' : undefined}
              >
                <Icon name={item.icon} />
                <span>{item.label}</span>
                {active && <span className="nav-active-dot" aria-hidden="true" />}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-foot">
          <div className="sidebar-session-action">
            {isAuthenticated ? (
              <Button
                variant="outline"
                full
                disabled={busy}
                onClick={() => { onCloseMenu?.(); onLogout?.(); }}
              >
                <Icon name="logout" size={15} /> Đăng xuất
              </Button>
            ) : (
              <Button variant="outline" full onClick={() => { onCloseMenu?.(); onOpenLogin?.(); }}>
                Đăng nhập / Mở phiên
              </Button>
            )}
          </div>
        </div>
      </aside>
    </>
  );
}
