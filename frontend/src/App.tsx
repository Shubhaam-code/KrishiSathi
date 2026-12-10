import { useEffect } from 'react';
import { AppLayout } from './components/app/AppLayout';
import { ErrorBoundary, LoadingOverlay } from './components/common';
import { useRoute } from './lib/router';
import type { RoutePath } from './lib/router';
import { SessionProvider, useSession } from './lib/session';
import { DoctorPage } from './pages/DoctorPage';
import { HomePage } from './pages/HomePage';
import { LoginPage } from './pages/LoginPage';
import { MandiPage } from './pages/MandiPage';
import { PlannerPage } from './pages/PlannerPage';

const TITLES: Record<RoutePath, string> = {
  '/': 'Home',
  '/doctor': 'Fasal Doctor',
  '/mandi': 'Mandi Bhav',
  '/planner': 'Khet Planner',
  '/login': 'Login',
};

function Page({ route }: { route: RoutePath }) {
  switch (route) {
    case '/doctor':
      return <DoctorPage />;
    case '/mandi':
      return <MandiPage />;
    case '/planner':
      return <PlannerPage />;
    case '/login':
      return <LoginPage />;
    default:
      return <HomePage />;
  }
}

/**
 * Every screen except Login needs an account. Logged-out visitors see the login page on
 * whatever URL they opened; once they sign in, that page renders in place.
 */
function Gate({ route }: { route: RoutePath }) {
  const { user, restoring } = useSession();
  if (restoring) return <LoadingOverlay message="Session check ho raha hai…" />;
  if (!user) return <LoginPage redirectedFrom={route === '/login' ? undefined : TITLES[route]} />;
  return <Page route={route} />;
}

export function App() {
  const route = useRoute();

  useEffect(() => {
    document.title = `${TITLES[route]} · KrishiSathi`;
  }, [route]);

  return (
    <SessionProvider>
      <AppLayout>
        {/* key resets the boundary (and page state) when navigating away from a crashed page */}
        <ErrorBoundary key={route}>
          <Gate route={route} />
        </ErrorBoundary>
      </AppLayout>
    </SessionProvider>
  );
}

export default App;
