# KrishiSathi Common UI Component Library

Reusable React 19 + TypeScript components located in `frontend/src/components/common/` (Issue #40).

## Components

| Component | File | Purpose |
| --- | --- | --- |
| `Button` | `Button.tsx` | Primary, secondary, outline, ghost, and danger buttons with `isLoading` spinner |
| `Input`, `Select` | `Input.tsx` | Accessible form fields with labels, validation error states, and helper text |
| `Card`, `CardHeader`, `CardContent`, `CardFooter` | `Card.tsx` | Structured content containers with elevated, outlined, and subtle variants |
| `Form`, `FormSection`, `FormActions` | `Form.tsx` | Form layout wrapper with top-level error alert banner |
| `Spinner`, `LoadingOverlay`, `Skeleton` | `Loader.tsx` | Inline and full-block async loading indicators |
| `ErrorBoundary` | `ErrorBoundary.tsx` | React error boundary with fallback UI and recovery action |
| `AppShell`, `Navbar`, `Container`, `Grid`, `Stack` | `Layout.tsx` | Responsive page shell and spacing primitives |

## Usage Example

```tsx
import {
  AppShell,
  Button,
  Card,
  CardContent,
  CardHeader,
  ErrorBoundary,
  Form,
  Input,
} from './components/common';

export function Example() {
  return (
    <AppShell brand="KrishiSathi AI">
      <ErrorBoundary>
        <Card variant="elevated">
          <CardHeader title="Quick Check" />
          <CardContent>
            <Form>
              <Input label="Crop Name" placeholder="Wheat" required />
              <Button type="submit">Submit</Button>
            </Form>
          </CardContent>
        </Card>
      </ErrorBoundary>
    </AppShell>
  );
}
```
