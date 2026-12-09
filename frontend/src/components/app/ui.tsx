import type { ReactNode } from 'react';
import { ApiError } from '../../lib/api';
import { Icon } from './Icon';
import type { IconName } from './Icon';

export function PageHeader({
  eyebrow,
  title,
  hindi,
  description,
  action,
}: {
  eyebrow: string;
  title: string;
  hindi?: string;
  description: ReactNode;
  action?: ReactNode;
}) {
  return (
    <header className="page-header">
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h1 className="page-title">
          {title}
          {hindi && <span className="page-title__hi" lang="hi">{hindi}</span>}
        </h1>
        <p className="page-desc">{description}</p>
      </div>
      {action && <div className="page-header__action">{action}</div>}
    </header>
  );
}

export function Panel({
  title,
  icon,
  subtitle,
  action,
  children,
  className = '',
  tone,
  lang,
}: {
  lang?: string;
  title?: string;
  icon?: IconName;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  tone?: 'leaf' | 'sun' | 'soil';
}) {
  return (
    <section className={['panel', tone ? `panel--${tone}` : '', className].filter(Boolean).join(' ')} lang={lang}>
      {(title || action) && (
        <div className="panel__head">
          <div className="panel__title-wrap">
            {icon && (
              <span className="panel__icon">
                <Icon name={icon} size={18} />
              </span>
            )}
            <div>
              {title && <h2 className="panel__title">{title}</h2>}
              {subtitle && <p className="panel__subtitle">{subtitle}</p>}
            </div>
          </div>
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

export function Stat({
  label,
  value,
  hint,
  emphasis,
}: {
  label: string;
  value: ReactNode;
  hint?: ReactNode;
  emphasis?: 'good' | 'bad';
}) {
  return (
    <div className={['stat', emphasis ? `stat--${emphasis}` : ''].filter(Boolean).join(' ')}>
      <span className="stat__label">{label}</span>
      <strong className="stat__value">{value}</strong>
      {hint && <span className="stat__hint">{hint}</span>}
    </div>
  );
}

export type BadgeTone = 'green' | 'amber' | 'red' | 'blue' | 'neutral';

export function Badge({ tone = 'neutral', children }: { tone?: BadgeTone; children: ReactNode }) {
  return <span className={`badge badge--${tone}`}>{children}</span>;
}

export function ErrorNotice({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const message =
    error instanceof ApiError || error instanceof Error ? error.message : 'Kuch gadbad ho gayi. Please try again.';
  return (
    <div className="notice notice--error" role="alert">
      <Icon name="alert" size={18} />
      <span>{message}</span>
      {onRetry && (
        <button type="button" className="notice__action" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({ icon, title, children }: { icon: IconName; title: string; children?: ReactNode }) {
  return (
    <div className="empty">
      <span className="empty__icon">
        <Icon name={icon} size={26} />
      </span>
      <p className="empty__title">{title}</p>
      {children && <div className="empty__body">{children}</div>}
    </div>
  );
}

/** Horizontal bar list — used for top-k predictions, mandi comparisons and profit breakdowns. */
export function BarList({
  items,
  format,
  highlightFirst = false,
}: {
  items: { label: string; value: number; tone?: 'leaf' | 'sun' | 'soil' | 'red' }[];
  format: (v: number) => string;
  highlightFirst?: boolean;
}) {
  const max = Math.max(...items.map((i) => Math.abs(i.value)), 1);
  return (
    <ul className="barlist">
      {items.map((item, i) => (
        <li key={`${item.label}-${i}`} className={highlightFirst && i === 0 ? 'is-top' : undefined}>
          <div className="barlist__row">
            <span className="barlist__label" title={item.label}>
              {item.label}
            </span>
            <span className="barlist__value">{format(item.value)}</span>
          </div>
          <div className="barlist__track">
            <div
              className={`barlist__fill barlist__fill--${item.tone ?? 'leaf'}`}
              style={{ width: `${Math.max(2, (Math.abs(item.value) / max) * 100)}%` }}
            />
          </div>
        </li>
      ))}
    </ul>
  );
}
