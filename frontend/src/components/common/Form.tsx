import type { FormHTMLAttributes, ReactNode } from 'react';
import './common.css';

export interface FormProps extends FormHTMLAttributes<HTMLFormElement> {
  errorMessage?: string | null;
}

/**
 * Structured form wrapper with optional top-level error alert banner.
 */
export function Form({
  children,
  errorMessage,
  className = '',
  ...rest
}: FormProps) {
  return (
    <form className={['ks-form', className].filter(Boolean).join(' ')} {...rest}>
      {errorMessage && (
        <div className="ks-alert ks-alert--error" role="alert">
          {errorMessage}
        </div>
      )}
      {children}
    </form>
  );
}

export interface FormSectionProps {
  title?: string;
  children: ReactNode;
}

export function FormSection({ title, children }: FormSectionProps) {
  return (
    <section className="ks-form__section">
      {title && <h4 className="ks-form__section-title">{title}</h4>}
      {children}
    </section>
  );
}

export function FormActions({ children }: { children: ReactNode }) {
  return <div className="ks-form__actions">{children}</div>;
}
