import type { ReactNode } from 'react';
import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { Link, useRoute } from '../../lib/router';
import type { RoutePath } from '../../lib/router';
import { useSession } from '../../lib/session';
import { Icon } from './Icon';
import type { IconName } from './Icon';

const NAV: { to: RoutePath; label: string; hindi: string; icon: IconName }[] = [
  { to: '/', label: 'Home', hindi: 'होम', icon: 'home' },
  { to: '/doctor', label: 'Fasal Doctor', hindi: 'फसल डॉक्टर', icon: 'leaf' },
  { to: '/mandi', label: 'Mandi Bhav', hindi: 'मंडी भाव', icon: 'mandi' },
  { to: '/planner', label: 'Khet Planner', hindi: 'खेत योजना', icon: 'planner' },
];

type ApiState = 'checking' | 'online' | 'offline';

function useApiStatus(): ApiState {
  const [state, setState] = useState<ApiState>('checking');
  useEffect(() => {
    let alive = true;
    const check = () =>
      api
        .health()
        .then(() => alive && setState('online'))
        .catch(() => alive && setState('offline'));
    void check();
    const id = window.setInterval(check, 60_000);
    return () => {
      alive = false;
      window.clearInterval(id);
    };
  }, []);
  return state;
}

export function Logo() {
  return (
    <span className="logo">
      <svg viewBox="0 0 40 40" width="34" height="34" aria-hidden="true">
        <circle cx="20" cy="20" r="20" fill="var(--leaf-700)" />
        <circle cx="28" cy="12" r="5" fill="var(--sun-400)" />
        <path d="M8 30c6-1 10-5 12-12 2 7 6 11 12 12" stroke="var(--cream)" strokeWidth="2.2" fill="none" strokeLinecap="round" />
        <path d="M20 18v14" stroke="var(--cream)" strokeWidth="2.2" strokeLinecap="round" />
      </svg>
      <span className="logo__text">
        Krishi<b>Sathi</b>
      </span>
    </span>
  );
}

function LanguageToggle() {
  const { language, setLanguage } = useSession();
  return (
    <div className="lang-toggle" role="group" aria-label="Advisory language">
      <button type="button" aria-pressed={language === 'en'} onClick={() => setLanguage('en')}>
        EN
      </button>
      <button type="button" aria-pressed={language === 'hi'} onClick={() => setLanguage('hi')} lang="hi">
        हिं
      </button>
    </div>
  );
}

function AccountBlock({ compact = false }: { compact?: boolean }) {
  const { user, logout, restoring } = useSession();
  if (restoring) return <span className="account account--loading" aria-hidden="true" />;
  if (!user) {
    return (
      <Link to="/login" className="btn-pill">
        <Icon name="user" size={16} /> <span className={compact ? 'hide-xs' : undefined}>{compact ? 'Login' : 'Login / Register'}</span>
      </Link>
    );
  }
  return (
    <div className="account">
      <span className="account__avatar" aria-hidden="true">
        {user.username.slice(0, 1).toUpperCase()}
      </span>
      {!compact && (
        <span className="account__meta">
          <b>{user.username}</b>
          <small title={user.email ?? undefined}>
            {user.email ?? (user.role === 'admin' ? 'Admin' : user.role === 'buyer' ? 'Buyer' : 'Kisan')}
          </small>
        </span>
      )}
      <button type="button" className="icon-btn" onClick={logout} aria-label="Log out" title="Log out">
        <Icon name="logout" size={17} />
      </button>
    </div>
  );
}

export function AppLayout({ children }: { children: ReactNode }) {
  const route = useRoute();
  const apiState = useApiStatus();

  return (
    <div className="layout">
      <aside className="sidebar">
        <Link to="/" className="sidebar__brand" aria-label="KrishiSathi home">
          <Logo />
        </Link>
        <nav className="sidebar__nav" aria-label="Main">
          {NAV.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="nav-link"
              aria-current={route === item.to ? 'page' : undefined}
            >
              <Icon name={item.icon} size={20} />
              <span>
                {item.label}
                <small lang="hi">{item.hindi}</small>
              </span>
            </Link>
          ))}
        </nav>
        <div className="sidebar__foot">
          <div className={`api-status api-status--${apiState}`} role="status">
            <span className="api-status__dot" aria-hidden="true" />
            {apiState === 'online' ? 'Server online' : apiState === 'offline' ? 'Server offline' : 'Checking server…'}
          </div>
          <LanguageToggle />
          <AccountBlock />
        </div>
      </aside>

      <div className="layout__main">
        <header className="topbar">
          <Link to="/" aria-label="KrishiSathi home">
            <Logo />
          </Link>
          <div className="topbar__actions">
            <span className={`api-status api-status--${apiState} api-status--dot-only`} title={`Server ${apiState}`}>
              <span className="api-status__dot" aria-hidden="true" />
            </span>
            <LanguageToggle />
            <AccountBlock compact />
          </div>
        </header>
        <main className="content" id="main">
          {apiState === 'offline' && (
            <div className="notice notice--warn offline-banner" role="alert">
              <Icon name="alert" size={18} />
              <span>
                Backend se connection nahi ho pa raha. Start the API with{' '}
                <code>uvicorn src.api.main:app --port 8000</code>.
              </span>
            </div>
          )}
          {children}
        </main>
      </div>

      <nav className="tabbar" aria-label="Main">
        {NAV.map((item) => (
          <Link key={item.to} to={item.to} className="tabbar__link" aria-current={route === item.to ? 'page' : undefined}>
            <Icon name={item.icon} size={22} />
            <span>{item.label.replace('Khet ', '').replace('Fasal ', '').replace(' Bhav', '')}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
}
