import type { SVGProps } from 'react';

/** Small inline icon set (24px grid, stroke-based) so the app ships without an icon dependency. */
const PATHS = {
  home: 'M3 10.5 12 3l9 7.5M5 9.5V21h5v-6h4v6h5V9.5',
  leaf: 'M5 21c0-9 5-15 15-16-1 10-7 15-15 16Zm0 0 8-8',
  mandi: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  planner: 'M12 21v-8m0 0C12 8 8.5 5 4 5c0 4.5 3.5 8 8 8Zm0 0c0-4 3-7 8-7 0 4-3 7-8 7Z',
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-8 9a8 8 0 0 1 16 0',
  logout: 'M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10',
  upload: 'M12 16V4m0 0-5 5m5-5 5 5M4 16v4h16v-4',
  drop: 'M12 3s7 7.6 7 12a7 7 0 1 1-14 0c0-4.4 7-12 7-12Z',
  sun: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm0-14v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
  thermo: 'M14 14.8V5a2 2 0 1 0-4 0v9.8a4 4 0 1 0 4 0Z',
  rain: 'M7 15a5 5 0 1 1 9.6-2H17a3 3 0 0 1 0 6H7a3 3 0 0 1 0-4Zm1 6-1 2m5-2-1 2m5-2-1 2',
  alert: 'M12 9v4m0 4h.01M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z',
  check: 'M20 6 9 17l-5-5',
  spark: 'M12 3v4m0 10v4M3 12h4m10 0h4M6 6l2.5 2.5m7 7L18 18M6 18l2.5-2.5m7-7L18 6',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14Zm10 3-5-5',
  arrow: 'M5 12h14m-6-6 6 6-6 6',
  globe: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Zm-9-9h18M12 3c2.5 2.5 3.5 5.5 3.5 9s-1 6.5-3.5 9c-2.5-2.5-3.5-5.5-3.5-9s1-6.5 3.5-9Z',
  refresh: 'M20 11a8 8 0 0 0-14.9-4M4 4v4h4m-4 5a8 8 0 0 0 14.9 4M20 20v-4h-4',
  x: 'M18 6 6 18M6 6l12 12',
  flask: 'M9 3h6m-5 0v6L4.5 18.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9V3M7 15h10',
  coins: 'M9 10c3.9 0 7-1.3 7-3s-3.1-3-7-3-7 1.3-7 3 3.1 3 7 3Zm-7-3v5c0 1.7 3.1 3 7 3m-7-3v5c0 1.7 3.1 3 7 3s7-1.3 7-3m-7-6c3.9 0 7-1.3 7-3m6 1c0 1.7-3.1 3-7 3',
} as const;

export type IconName = keyof typeof PATHS;

export function Icon({ name, size = 20, ...rest }: { name: IconName; size?: number } & SVGProps<SVGSVGElement>) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
      {...rest}
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
