import type { ChangeEvent, DragEvent } from 'react';
import { useEffect, useRef, useState } from 'react';
import { Button } from '../components/common';
import { Icon } from '../components/app/Icon';
import { Badge, BarList, EmptyState, ErrorNotice, PageHeader, Panel } from '../components/app/ui';
import { api, ApiError } from '../lib/api';
import { pct, prettyClass } from '../lib/format';
import { useSession } from '../lib/session';
import type { DiseaseDetectResult } from '../lib/types';

const MAX_BYTES = 10 * 1024 * 1024;
const ACCEPTED = ['image/jpeg', 'image/png', 'image/webp', 'image/avif'];

function validateFile(file: File): string | null {
  if (!ACCEPTED.includes(file.type)) return 'Sirf JPG, PNG, WEBP ya AVIF photo upload karein.';
  if (file.size > MAX_BYTES) return 'Photo 10 MB se chhoti honi chahiye.';
  return null;
}

function ModelUnavailable({ message }: { message: string }) {
  return (
    <Panel tone="sun" icon="flask" title="Model abhi taiyaar nahi hai" subtitle="Disease model is not available on this server">
      <p className="muted" style={{ marginTop: 0 }}>
        Server ne bataya: <em>{message}</em>
      </p>
      <ol className="steps">
        <li>
          <span>
            ML dependencies install karein: <code>pip install -r ml/requirements-ml.txt</code>
          </span>
        </li>
        <li>
          <span>
            Model train karein ya checkpoint <code>ml/models/</code> mein rakhein (see <code>ml/README.md</code>).
          </span>
        </li>
        <li>
          <span>Backend restart karke photo dobara bhejein.</span>
        </li>
      </ol>
    </Panel>
  );
}

function Result({ result }: { result: DiseaseDetectResult }) {
  const adv = result.advisory;
  const healthy = adv.is_healthy;
  const confidence = Math.round(result.confidence * 100);
  const ringColor = healthy ? 'var(--leaf-500)' : result.is_uncertain ? 'var(--sun-500)' : 'var(--red-600)';
  const lang = adv.language === 'hi' ? 'hi' : undefined;

  return (
    <div className="planner-results fade-in" lang={lang}>
      <Panel>
        <div className="diagnosis">
          <div className="ring" style={{ ['--p' as string]: confidence, ['--ring-color' as string]: ringColor }}>
            <div>
              <span>{confidence}%</span>
              <small>sure</small>
            </div>
          </div>
          <div style={{ flex: 1, minWidth: 220 }}>
            <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
              {healthy ? <Badge tone="green">Swasth · Healthy</Badge> : <Badge tone="red">Bimari mili · Disease</Badge>}
              {result.is_uncertain && <Badge tone="amber">Kam bharosa · Low confidence</Badge>}
            </div>
            <h2 className="diagnosis__name">{adv.display_name || prettyClass(result.predicted_class)}</h2>
            <p className="diagnosis__summary">{adv.summary}</p>
          </div>
        </div>
        {result.is_uncertain && (
          <div className="notice notice--warn" style={{ marginTop: '1rem' }}>
            <Icon name="alert" size={18} />
            <span>Model ko pakka yakeen nahi hai. Saaf roshni mein ek patti ki close-up photo dobara lein.</span>
          </div>
        )}
      </Panel>

      <div className="advice-grid">
        <div className="advice-block">
          <h3>Kya karein · Actions</h3>
          <ul className="list-clean list-check">
            {adv.actions.map((a) => (
              <li key={a}>
                <Icon name="check" size={16} />
                <span>{a}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="advice-block">
          <h3>Bachav · Prevention</h3>
          <ul className="list-clean list-check">
            {adv.prevention.map((a) => (
              <li key={a}>
                <Icon name="check" size={16} />
                <span>{a}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="advice-block">
          <h3>Kyun hua · Why</h3>
          <p>{adv.why_it_happened}</p>
        </div>
        <div className="advice-block">
          <h3>Doosri sambhavnayein · Other possibilities</h3>
          <BarList
            highlightFirst
            items={result.top_k.map((p, i) => ({
              label: prettyClass(p.class),
              value: p.confidence,
              tone: i === 0 ? (healthy ? 'leaf' : 'red') : 'sun',
            }))}
            format={(v) => pct(v, 1)}
          />
        </div>
      </div>

      {result.gradcam_base64 && (
        <Panel title="Model ne kahan dekha" subtitle="Grad-CAM heatmap — red areas drove the prediction" icon="spark">
          <img className="gradcam" src={`data:image/png;base64,${result.gradcam_base64}`} alt="Grad-CAM heatmap of the uploaded leaf" />
        </Panel>
      )}
      <p className="small muted" style={{ margin: 0 }}>
        Source: {adv.source === 'verified_kb' ? 'KrishiSathi verified knowledge base' : adv.source}. Gambhir halat mein
        apne nazdeeki Krishi Vigyan Kendra se salah lein.
      </p>
    </div>
  );
}

export function DoctorPage() {
  const { language, setLanguage } = useSession();
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [gradcam, setGradcam] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [result, setResult] = useState<DiseaseDetectResult | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Object URLs are created when a file is picked and revoked when replaced or on unmount.
  const previewRef = useRef<string | null>(null);
  const showPreview = (f: File | null) => {
    if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    previewRef.current = f ? URL.createObjectURL(f) : null;
    setPreview(previewRef.current);
  };
  useEffect(
    () => () => {
      if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    },
    [],
  );

  const pick = (f: File | undefined) => {
    if (!f) return;
    const problem = validateFile(f);
    setResult(null);
    if (problem) {
      setError(new Error(problem));
      return;
    }
    setError(null);
    setFile(f);
    showPreview(f);
  };

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    pick(e.dataTransfer.files[0]);
  };

  const reset = () => {
    setFile(null);
    showPreview(null);
    setResult(null);
    setError(null);
    if (inputRef.current) inputRef.current.value = '';
  };

  const analyze = async () => {
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      setResult(await api.detectDisease(file, { language, includeGradcam: gradcam }));
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const modelDown = error instanceof ApiError && error.status === 503;

  // A single file input: overlays the empty dropzone, or stays hidden behind the "change" button.
  const fileInput = (
    <input
      ref={inputRef}
      type="file"
      accept={ACCEPTED.join(',')}
      aria-label="Upload leaf photo"
      hidden={Boolean(preview)}
      onChange={(e: ChangeEvent<HTMLInputElement>) => pick(e.target.files?.[0])}
    />
  );

  return (
    <>
      <PageHeader
        eyebrow="AI crop diagnosis"
        title="Fasal Doctor"
        hindi="फसल डॉक्टर"
        description="Bimaar patti ki saaf photo upload karein. AI bimari pehchanega aur ilaaj, kaaran aur bachav ke tareeke batayega."
      />

      <div className="split">
        <Panel title="Patti ki photo" subtitle="Leaf photo · JPG, PNG, WEBP, AVIF · max 10 MB" icon="upload">
          {preview ? (
            <div className="dropzone dropzone--preview">
              <img src={preview} alt="Selected leaf" />
              <div className="preview-actions">
                <button type="button" className="icon-btn" onClick={() => inputRef.current?.click()} aria-label="Change photo" title="Change photo">
                  <Icon name="refresh" size={17} />
                </button>
                <button type="button" className="icon-btn" onClick={reset} aria-label="Remove photo" title="Remove photo">
                  <Icon name="x" size={17} />
                </button>
              </div>
              <span className="preview-name">{file?.name}</span>
              {fileInput}
            </div>
          ) : (
            <div
              className={`dropzone${dragging ? ' is-dragging' : ''}`}
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
            >
              <span className="dropzone__icon">
                <Icon name="leaf" size={30} />
              </span>
              <p className="dropzone__title">Photo yahan chhodein</p>
              <p className="dropzone__hint">ya click karke gallery / camera se chunein</p>
              {fileInput}
            </div>
          )}
          <div className="doctor-options">
            <div className="option-row">
              <span>Salah ki bhasha</span>
              <div className="segmented" role="group" aria-label="Advice language">
                <button type="button" aria-pressed={language === 'en'} onClick={() => setLanguage('en')}>
                  English
                </button>
                <button type="button" aria-pressed={language === 'hi'} onClick={() => setLanguage('hi')} lang="hi">
                  हिंदी
                </button>
              </div>
            </div>
            <label className="check">
              <input type="checkbox" checked={gradcam} onChange={(e) => setGradcam(e.target.checked)} />
              Heatmap dikhayein (Grad-CAM)
            </label>
            <Button size="lg" fullWidth onClick={analyze} disabled={!file} isLoading={busy} leftIcon={<Icon name="spark" size={18} />}>
              {busy ? 'Jaanch ho rahi hai…' : 'Jaanch karein'}
            </Button>
          </div>
        </Panel>

        <div className="planner-results">
          {modelDown ? (
            <ModelUnavailable message={(error as ApiError).message} />
          ) : error ? (
            <ErrorNotice error={error} />
          ) : null}
          {result ? (
            <Result result={result} />
          ) : (
            !modelDown && (
              <Panel>
                <EmptyState icon="leaf" title="Report yahan dikhegi">
                  Achhi photo ke liye: ek hi patti, din ki roshni, aur bimari wala hissa saaf dikhe.
                </EmptyState>
                <ol className="steps">
                  <li>Bimaar patti ki close-up photo lein</li>
                  <li>Photo upload karke “Jaanch karein” dabayein</li>
                  <li>Bimari, ilaaj aur bachav ki salah padhein</li>
                </ol>
              </Panel>
            )
          )}
        </div>
      </div>
    </>
  );
}
