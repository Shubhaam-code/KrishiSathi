import type { InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from 'react';
import { useId } from 'react';
import './common.css';

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  helperText?: string;
  error?: string;
  leftIcon?: ReactNode;
}

/**
 * Accessible form text input with label, icon slot, helper text, and error message.
 */
export function Input({
  label,
  helperText,
  error,
  leftIcon,
  required,
  id,
  className = '',
  ...rest
}: InputProps) {
  const generatedId = useId();
  const inputId = id ?? generatedId;

  return (
    <div className="ks-field">
      {label && (
        <label htmlFor={inputId} className="ks-label">
          {label}
          {required && <span className="ks-required" aria-hidden="true">*</span>}
        </label>
      )}
      <div className="ks-input-wrap">
        {leftIcon && <span className="ks-input-icon-left">{leftIcon}</span>}
        <input
          id={inputId}
          required={required}
          aria-invalid={Boolean(error)}
          className={[
            'ks-input',
            leftIcon ? 'ks-input--with-left' : '',
            error ? 'ks-input--error' : '',
            className,
          ]
            .filter(Boolean)
            .join(' ')}
          {...rest}
        />
      </div>
      {error ? (
        <span className="ks-error-text" role="alert">
          {error}
        </span>
      ) : (
        helperText && <span className="ks-helper">{helperText}</span>
      )}
    </div>
  );
}

export interface SelectOption {
  label: string;
  value: string;
}

export interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  helperText?: string;
  error?: string;
  options: SelectOption[];
}

/**
 * Accessible dropdown select input with consistent field styling.
 */
export function Select({
  label,
  helperText,
  error,
  options,
  required,
  id,
  className = '',
  ...rest
}: SelectProps) {
  const generatedId = useId();
  const selectId = id ?? generatedId;

  return (
    <div className="ks-field">
      {label && (
        <label htmlFor={selectId} className="ks-label">
          {label}
          {required && <span className="ks-required" aria-hidden="true">*</span>}
        </label>
      )}
      <select
        id={selectId}
        required={required}
        aria-invalid={Boolean(error)}
        className={['ks-select', error ? 'ks-input--error' : '', className]
          .filter(Boolean)
          .join(' ')}
        {...rest}
      >
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {error ? (
        <span className="ks-error-text" role="alert">
          {error}
        </span>
      ) : (
        helperText && <span className="ks-helper">{helperText}</span>
      )}
    </div>
  );
}
