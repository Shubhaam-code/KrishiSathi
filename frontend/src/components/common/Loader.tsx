import './common.css';

export interface SpinnerProps {
  size?: number;
  label?: string;
}

/**
 * Inline circular loading spinner.
 */
export function Spinner({ size = 20, label = 'Loading' }: SpinnerProps) {
  return (
    <span
      className="ks-spinner"
      role="status"
      aria-label={label}
      style={{ width: size, height: size }}
    />
  );
}

export interface LoadingOverlayProps {
  message?: string;
}

/**
 * Centered loading block for async API requests and predictions.
 */
export function LoadingOverlay({ message = 'Processing request...' }: LoadingOverlayProps) {
  return (
    <div className="ks-loader-overlay" role="status" aria-live="polite">
      <Spinner size={32} label={message} />
      <span>{message}</span>
    </div>
  );
}

export interface SkeletonProps {
  width?: string;
  height?: string;
}

/**
 * Shimmer placeholder block for loading cards or table rows.
 */
export function Skeleton({ width = '100%', height = '1rem' }: SkeletonProps) {
  return <div className="ks-skeleton" aria-hidden="true" style={{ width, height }} />;
}
