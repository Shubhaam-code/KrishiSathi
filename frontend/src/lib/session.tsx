import type { ReactNode } from 'react';
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { api, ApiError, tokenStore, UNAUTHORIZED_EVENT } from './api';
import type { Language, User } from './types';

interface SessionValue {
  user: User | null;
  /** True while a stored token is being validated against /auth/me on first load. */
  restoring: boolean;
  /** `identifier` is the username or the email. */
  login: (identifier: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  language: Language;
  setLanguage: (lang: Language) => void;
}

const SessionContext = createContext<SessionValue | null>(null);
const LANG_KEY = 'krishisathi.lang';

function readLanguage(): Language {
  try {
    return localStorage.getItem(LANG_KEY) === 'hi' ? 'hi' : 'en';
  } catch {
    return 'en';
  }
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [restoring, setRestoring] = useState(() => Boolean(tokenStore.get()));
  const [language, setLanguageState] = useState<Language>(readLanguage);

  useEffect(() => {
    if (!tokenStore.get()) return;
    const ctrl = new AbortController();
    api
      .me(ctrl.signal)
      .then(setUser)
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        // Expired/invalid token: drop it. Network errors keep the token for a later retry.
        if (err instanceof ApiError && err.status === 401) tokenStore.set(null);
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setRestoring(false);
      });
    return () => ctrl.abort();
  }, []);

  const login = useCallback(async (identifier: string, password: string) => {
    const { access_token } = await api.login(identifier, password);
    tokenStore.set(access_token);
    setUser(await api.me());
  }, []);

  const register = useCallback(
    async (username: string, email: string, password: string) => {
      await api.register(username, email, password);
      await login(username, password);
    },
    [login],
  );

  const logout = useCallback(() => {
    tokenStore.set(null);
    setUser(null);
  }, []);

  // Server said our token is no longer valid (expired / revoked): drop the session.
  useEffect(() => {
    window.addEventListener(UNAUTHORIZED_EVENT, logout);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, logout);
  }, [logout]);

  const setLanguage = useCallback((lang: Language) => {
    setLanguageState(lang);
    try {
      localStorage.setItem(LANG_KEY, lang);
    } catch {
      /* ignore */
    }
  }, []);

  const value = useMemo(
    () => ({ user, restoring, login, register, logout, language, setLanguage }),
    [user, restoring, login, register, logout, language, setLanguage],
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

// eslint-disable-next-line react/only-export-components
export function useSession(): SessionValue {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error('useSession must be used inside <SessionProvider>');
  return ctx;
}
