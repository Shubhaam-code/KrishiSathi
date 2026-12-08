import type { FormEvent } from 'react';
import { useState } from 'react';
import { AnalyticsDashboard } from './components/Dashboard/AnalyticsDashboard';
import {
  AppShell,
  Button,
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  ErrorBoundary,
  Form,
  FormActions,
  FormSection,
  Grid,
  Input,
  LoadingOverlay,
  Select,
  Skeleton,
  Stack,
} from './components/common';

export function App() {
  const [cropName, setCropName] = useState('Wheat');
  const [areaAcres, setAreaAcres] = useState('4');
  const [language, setLanguage] = useState('en');
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submittedNote, setSubmittedNote] = useState<string | null>(null);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const numericArea = Number(areaAcres);
    if (!cropName.trim()) {
      setFormError('Crop name is required.');
      return;
    }
    if (Number.isNaN(numericArea) || numericArea <= 0) {
      setFormError('Farm area must be a positive number.');
      return;
    }

    setFormError(null);
    setIsSubmitting(true);
    setSubmittedNote(null);

    window.setTimeout(() => {
      setIsSubmitting(false);
      setSubmittedNote(
        `Saved profile for ${cropName.trim()} (${numericArea} acres, language: ${language.toUpperCase()}).`,
      );
    }, 350);
  };

  return (
    <AppShell
      brand={<span>KrishiSathi AI</span>}
      headerActions={
        <Stack direction="row" gap="0.5rem">
          <Button variant="ghost" size="sm" onClick={() => setLanguage(language === 'en' ? 'hi' : 'en')}>
            Language: {language.toUpperCase()}
          </Button>
          <Button variant="primary" size="sm" onClick={() => window.open('/docs', '_blank')}>
            API Docs
          </Button>
        </Stack>
      }
      footer={<span>KrishiSathi AI · React {import.meta.env.MODE} · Component Library (Issue #40)</span>}
    >
      <ErrorBoundary>
        <Stack gap="1.5rem">
          <div>
            <h1 style={{ margin: '0 0 0.35rem', fontSize: '1.75rem' }}>
              KrishiSathi Frontend &amp; Common UI Library
            </h1>
            <p style={{ margin: 0, color: '#475569' }}>
              Initialized with React 19 + TypeScript + Vite and reusable UI primitives under{' '}
              <code>src/components/common/</code>.
            </p>
          </div>

          <AnalyticsDashboard />

          <Grid minChildWidth="320px">
            <Card variant="elevated">
              <CardHeader
                title="Farm Crop Advisory Form"
                subtitle="Built with Form, Input, Select, and Button components"
              />
              <CardContent>
                <Form errorMessage={formError} onSubmit={handleSubmit}>
                  <FormSection title="Crop Details">
                    <Input
                      label="Crop Name"
                      value={cropName}
                      onChange={(e) => setCropName(e.target.value)}
                      placeholder="e.g. Wheat, Rice, Tomato"
                      helperText="Enter the primary crop grown on this plot."
                      required
                    />
                    <Input
                      label="Area (Acres)"
                      type="number"
                      step="0.5"
                      value={areaAcres}
                      onChange={(e) => setAreaAcres(e.target.value)}
                      required
                    />
                    <Select
                      label="Advisory Language"
                      value={language}
                      onChange={(e) => setLanguage(e.target.value)}
                      options={[
                        { label: 'English (en)', value: 'en' },
                        { label: 'Hindi (hi)', value: 'hi' },
                      ]}
                    />
                  </FormSection>
                  <FormActions>
                    <Button
                      variant="outline"
                      onClick={() => {
                        setCropName('Wheat');
                        setAreaAcres('4');
                        setFormError(null);
                        setSubmittedNote(null);
                      }}
                    >
                      Reset
                    </Button>
                    <Button type="submit" isLoading={isSubmitting}>
                      Save Crop Profile
                    </Button>
                  </FormActions>
                </Form>
              </CardContent>
              {submittedNote && (
                <CardFooter>
                  <span>{submittedNote}</span>
                </CardFooter>
              )}
            </Card>

            <Card variant="outlined">
              <CardHeader
                title="Component Variants &amp; Loaders"
                subtitle="Buttons, loading overlays, and skeletons"
              />
              <CardContent>
                <Stack gap="1rem">
                  <Stack direction="row" gap="0.5rem">
                    <Button variant="primary" size="sm">Primary</Button>
                    <Button variant="secondary" size="sm">Secondary</Button>
                    <Button variant="outline" size="sm">Outline</Button>
                    <Button variant="danger" size="sm">Danger</Button>
                  </Stack>
                  {isSubmitting ? (
                    <LoadingOverlay message="Updating crop advisory..." />
                  ) : (
                    <Stack gap="0.5rem">
                      <Skeleton height="1.1rem" width="75%" />
                      <Skeleton height="1.1rem" width="100%" />
                      <Skeleton height="1.1rem" width="60%" />
                    </Stack>
                  )}
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        </Stack>
      </ErrorBoundary>
    </AppShell>
  );
}

export default App;
