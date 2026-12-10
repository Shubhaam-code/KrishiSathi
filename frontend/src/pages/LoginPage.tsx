import type { FormEvent } from 'react';
import { useEffect, useState } from 'react';
import { Button, Input } from '../components/common';
import { Icon } from '../components/app/Icon';
import { Logo } from '../components/app/AppLayout';
import { ErrorNotice } from '../components/app/ui';
import { ApiError } from '../lib/api';
import { navigate } from '../lib/router';
import { useSession } from '../lib/session';

type Mode = 'login' | 'register';

const USERNAME_RE = /^[a-zA-Z0-9_]{3,50}$/;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const strongPassword = (p: string) => p.length >= 8 && /[A-Za-z]/.test(p) && /\d/.test(p);

/** `redirectedFrom` is set when a logged-out visitor tried to open a protected page. */
export function LoginPage({ redirectedFrom }: { redirectedFrom?: string } = {}) {
  const { user, login, register } = useSession();
  const [mode, setMode] = useState<Mode>('login');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [touched, setTouched] = useState(false);

  useEffect(() => {
    if (user && !redirectedFrom) navigate('/');
  }, [user, redirectedFrom]);

  const isRegister = mode === 'register';
  const usernameError = !touched
    ? undefined
    : isRegister
      ? USERNAME_RE.test(username) ? undefined : '3–50 akshar: sirf letters, numbers aur underscore (_).'
      : username.trim().length >= 3 ? undefined : 'Username ya email likhein.';
  const emailError = touched && isRegister && !EMAIL_RE.test(email.trim()) ? 'Sahi email likhein, jaise naam@gmail.com' : undefined;
  const passwordError = !touched
    ? undefined
    : isRegister
      ? strongPassword(password) ? undefined : 'Kam se kam 8 akshar, jisme ek letter aur ek number ho.'
      : password.length >= 8 ? undefined : 'Password kam se kam 8 akshar ka ho.';
  const confirmError = touched && mode === 'register' && confirm !== password ? 'Dono password match nahi kar rahe.' : undefined;

  const switchMode = (m: Mode) => {
    setMode(m);
    setError(null);
    setTouched(false);
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setTouched(true);
    const valid = isRegister
      ? USERNAME_RE.test(username) && EMAIL_RE.test(email.trim()) && strongPassword(password) && confirm === password
      : username.trim().length >= 3 && password.length >= 8;
    if (!valid) return;
    setBusy(true);
    setError(null);
    try {
      if (isRegister) await register(username, email.trim(), password);
      else await login(username.trim(), password);
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setError(
          new Error(
            /email/i.test(err.message)
              ? 'Is email se pehle hi account bana hua hai. Login karein.'
              : 'Yeh username pehle se liya gaya hai. Doosra chunein ya login karein.',
          ),
        );
      } else if (err instanceof ApiError && err.status === 500 && mode === 'register') {
        setError(new Error('Server par login setup adhoora hai (JWT_SECRET_KEY set nahi hai). Admin se sampark karein.'));
      } else {
        setError(err);
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth fade-in">
      <div className="auth__art">
        <div style={{ position: 'relative' }}>
          <Logo />
        </div>
        <div>
          <h2>
            Kheti ka smart
            <br />
            saathi.
          </h2>
          <p>Ek account se apni fasal, mandi aur khet ki planning ek jagah sambhaliye.</p>
        </div>
        <ul className="auth__perks">
          <li>
            <Icon name="leaf" size={18} /> Photo se fasal ki bimari pehchaan
          </li>
          <li>
            <Icon name="mandi" size={18} /> Roz ke mandi bhav, AGMARKNET se
          </li>
          <li>
            <Icon name="coins" size={18} /> Upaj aur munafe ka hisaab
          </li>
        </ul>
      </div>

      <div className="auth__form">
        <div>
          <p className="eyebrow">{mode === 'login' ? 'Welcome back' : 'Naya account'}</p>
          <h1>{mode === 'login' ? 'Login karein' : 'Register karein'}</h1>
        </div>

        {redirectedFrom && (
          <div className="notice notice--info" role="status">
            <Icon name="user" size={18} />
            <span>
              <b>{redirectedFrom}</b> dekhne ke liye pehle login karein. Naye ho to Register par account banayein.
            </span>
          </div>
        )}

        <div className="segmented" role="tablist" aria-label="Login or register">
          <button type="button" role="tab" aria-selected={mode === 'login'} onClick={() => switchMode('login')}>
            Login
          </button>
          <button type="button" role="tab" aria-selected={mode === 'register'} onClick={() => switchMode('register')}>
            Register
          </button>
        </div>

        <form onSubmit={submit} noValidate>
          <Input
            label={isRegister ? 'Username' : 'Username ya email'}
            autoComplete={isRegister ? 'username' : 'username email'}
            autoCapitalize="none"
            spellCheck={false}
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            error={usernameError}
            helperText={isRegister ? 'Letters, numbers aur _ · 3–50 akshar' : undefined}
            leftIcon={<Icon name="user" size={17} />}
          />
          {isRegister && (
            <Input
              label="Email"
              type="email"
              autoComplete="email"
              autoCapitalize="none"
              spellCheck={false}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              error={emailError}
            />
          )}
          <div className="password-field">
            <Input
              label="Password"
              type={showPassword ? 'text' : 'password'}
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              error={passwordError}
            />
            {!passwordError && (
              <button
                type="button"
                className="icon-btn"
                onClick={() => setShowPassword((s) => !s)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? 'HIDE' : 'SHOW'}
              </button>
            )}
          </div>
          {mode === 'register' && (
            <Input
              label="Password dobara"
              type={showPassword ? 'text' : 'password'}
              autoComplete="new-password"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              error={confirmError}
            />
          )}
          {error ? <ErrorNotice error={error} /> : null}
          <Button type="submit" size="lg" fullWidth isLoading={busy}>
            {mode === 'login' ? 'Login' : 'Account banayein'}
          </Button>
        </form>

        <p className="small muted" style={{ margin: 0 }}>
          {mode === 'login' ? 'Naya account chahiye? ' : 'Pehle se account hai? '}
          <button
            type="button"
            className="notice__action"
            style={{ marginLeft: 0, color: 'var(--leaf-700)' }}
            onClick={() => switchMode(mode === 'login' ? 'register' : 'login')}
          >
            {mode === 'login' ? 'Register karein' : 'Login karein'}
          </button>
        </p>
      </div>
    </div>
  );
}
