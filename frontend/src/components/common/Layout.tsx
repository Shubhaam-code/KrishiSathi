import type { CSSProperties, ReactNode } from 'react';
import './common.css';

export interface NavbarProps {
  brand: ReactNode;
  actions?: ReactNode;
}

export function Navbar({ brand, actions }: NavbarProps) {
  return (
    <header className="ks-navbar">
      <div className="ks-navbar__brand">{brand}</div>
      {actions && <div>{actions}</div>}
    </header>
  );
}

export function Container({
  children,
  className = '',
}: {
  children: ReactNode;
  className?: string;
}) {
  return <div className={['ks-container', className].filter(Boolean).join(' ')}>{children}</div>;
}

export interface GridProps {
  children: ReactNode;
  columns?: number;
  minChildWidth?: string;
  gap?: string;
}

export function Grid({
  children,
  columns,
  minChildWidth = '280px',
  gap = '1.25rem',
}: GridProps) {
  const style: CSSProperties = {
    gap,
    gridTemplateColumns: columns
      ? `repeat(${columns}, minmax(0, 1fr))`
      : `repeat(auto-fit, minmax(${minChildWidth}, 1fr))`,
  };
  return (
    <div className="ks-grid" style={style}>
      {children}
    </div>
  );
}

export interface StackProps {
  children: ReactNode;
  direction?: 'row' | 'column';
  gap?: string;
  align?: CSSProperties['alignItems'];
  justify?: CSSProperties['justifyContent'];
}

export function Stack({
  children,
  direction = 'column',
  gap = '0.75rem',
  align,
  justify,
}: StackProps) {
  return (
    <div
      className="ks-stack"
      style={{ flexDirection: direction, gap, alignItems: align, justifyContent: justify }}
    >
      {children}
    </div>
  );
}

export interface AppShellProps {
  brand: ReactNode;
  headerActions?: ReactNode;
  footer?: ReactNode;
  children: ReactNode;
}

/**
 * Top-level page layout providing Navbar, responsive Container, and Footer.
 */
export function AppShell({ brand, headerActions, footer, children }: AppShellProps) {
  return (
    <div className="ks-shell">
      <Navbar brand={brand} actions={headerActions} />
      <main className="ks-main">
        <Container>{children}</Container>
      </main>
      {footer && <footer className="ks-footer">{footer}</footer>}
    </div>
  );
}
