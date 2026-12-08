import type { HTMLAttributes, ReactNode } from 'react';
import './common.css';

export type CardVariant = 'elevated' | 'outlined' | 'subtle';

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant;
}

/**
 * Container card for grouping agricultural metrics, forms, and advisories.
 */
export function Card({
  children,
  variant = 'outlined',
  className = '',
  ...rest
}: CardProps) {
  return (
    <div className={['ks-card', `ks-card--${variant}`, className].filter(Boolean).join(' ')} {...rest}>
      {children}
    </div>
  );
}

export interface CardHeaderProps {
  title: string;
  subtitle?: string;
  action?: ReactNode;
}

export function CardHeader({ title, subtitle, action }: CardHeaderProps) {
  return (
    <div className="ks-card__header">
      <div>
        <h3 className="ks-card__title">{title}</h3>
        {subtitle && <p className="ks-card__subtitle">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}

export function CardContent({
  children,
  className = '',
  ...rest
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={['ks-card__body', className].filter(Boolean).join(' ')} {...rest}>
      {children}
    </div>
  );
}

export function CardFooter({
  children,
  className = '',
  ...rest
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={['ks-card__footer', className].filter(Boolean).join(' ')} {...rest}>
      {children}
    </div>
  );
}
