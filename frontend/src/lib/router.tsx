/* eslint-disable react/only-export-components -- tiny router module: hook + helper + Link live together */
import type { AnchorHTMLAttributes, MouseEvent } from 'react';
import { useSyncExternalStore } from 'react';

/**
 * Tiny hash router: routes look like `#/mandi`. Hash routing works on any static host
 * (no server rewrites needed), which keeps deployment of the built SPA trivial.
 */
export type RoutePath = '/' | '/doctor' | '/mandi' | '/planner' | '/login';

const KNOWN: RoutePath[] = ['/', '/doctor', '/mandi', '/planner', '/login'];

function readRoute(): RoutePath {
  const raw = window.location.hash.replace(/^#/, '').split('?')[0] || '/';
  return (KNOWN as string[]).includes(raw) ? (raw as RoutePath) : '/';
}

function subscribe(onChange: () => void) {
  window.addEventListener('hashchange', onChange);
  return () => window.removeEventListener('hashchange', onChange);
}

export function useRoute(): RoutePath {
  return useSyncExternalStore(subscribe, readRoute, () => '/');
}

export function navigate(to: RoutePath) {
  if (readRoute() !== to) window.location.hash = to;
  window.scrollTo({ top: 0 });
}

export interface LinkProps extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'href'> {
  to: RoutePath;
}

export function Link({ to, onClick, ...rest }: LinkProps) {
  const handle = (e: MouseEvent<HTMLAnchorElement>) => {
    onClick?.(e);
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    navigate(to);
  };
  return <a href={`#${to}`} onClick={handle} {...rest} />;
}
