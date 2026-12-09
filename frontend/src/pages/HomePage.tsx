import { useEffect, useState } from 'react';
import { Select, Skeleton } from '../components/common';
import { Icon } from '../components/app/Icon';
import type { IconName } from '../components/app/Icon';
import { EmptyState, ErrorNotice, Panel } from '../components/app/ui';
import { api } from '../lib/api';
import { CROP_OPTIONS, cropEmoji } from '../lib/constants';
import { greeting, inr, shortDate } from '../lib/format';
import { Link } from '../lib/router';
import type { RoutePath } from '../lib/router';
import { useSession } from '../lib/session';
import type { IrrigationResult, MarketSummary } from '../lib/types';

const TILES: { to: RoutePath; icon: IconName; tone: string; title: string; hindi: string; text: string }[] = [
  {
    to: '/doctor',
    icon: 'leaf',
    tone: 'leaf',
    title: 'Fasal Doctor',
    hindi: 'फसल डॉक्टर',
    text: 'Patti ki photo daalein — bimari, kaaran aur ilaaj turant jaanein.',
  },
  {
    to: '/mandi',
    icon: 'mandi',
    tone: 'sun',
    title: 'Mandi Bhav',
    hindi: 'मंडी भाव',
    text: 'AGMARKNET se aaj ke bhav, aas-paas ki mandiyon ki tulna.',
  },
  {
    to: '/planner',
    icon: 'planner',
    tone: 'soil',
    title: 'Khet Planner',
    hindi: 'खेत योजना',
    text: 'Upaj ka andaza, khaad ki matra, sinchai aur munafa — ek saath.',
  },
];

function HeroFields() {
  // Decorative furrows + sprouts along the bottom of the hero.
  return (
    <svg className="hero__fields" viewBox="0 0 800 120" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 70 C 200 40, 420 95, 800 55 L 800 120 L 0 120 Z" fill="rgb(255 255 255 / 0.07)" />
      <path d="M0 95 C 240 70, 500 120, 800 85 L 800 120 L 0 120 Z" fill="rgb(18 48 31 / 0.28)" />
      {Array.from({ length: 18 }).map((_, i) => {
        const x = 30 + i * 44;
        const y = 92 + Math.sin(i * 0.9) * 6;
        return (
          <g key={i} stroke="rgb(201 226 198 / 0.55)" strokeWidth="2" strokeLinecap="round" fill="none">
            <path d={`M${x} ${y} v-14`} />
            <path d={`M${x} ${y - 8} c-6 -2 -9 -7 -9 -11 c5 0 8 4 9 11`} />
            <path d={`M${x} ${y - 11} c6 -2 9 -7 9 -11 c-5 0 -8 4 -9 11`} />
          </g>
        );
      })}
    </svg>
  );
}

function MandiSnapshot() {
  const [data, setData] = useState<MarketSummary | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const ctrl = new AbortController();
    api
      .marketSummary({ limit: 5 }, ctrl.signal)
      .then(setData)
      .catch((err: unknown) => {
        if (!(err instanceof DOMException && err.name === 'AbortError')) setError(err);
      });
    return () => ctrl.abort();
  }, [attempt]);

  return (
    <Panel
      title="Aaj ke Mandi Bhav"
      subtitle="Latest prices saved in KrishiSathi"
      icon="mandi"
      tone="sun"
      action={
        <Link to="/mandi" className="btn-pill">
          Sab dekhein <Icon name="arrow" size={15} />
        </Link>
      }
    >
      {error ? (
        <ErrorNotice
          error={error}
          onRetry={() => {
            setError(null);
            setAttempt((n) => n + 1);
          }}
        />
      ) : !data ? (
        <div className="price-rows">
          {[0, 1, 2].map((i) => (
            <Skeleton key={i} height="58px" />
          ))}
        </div>
      ) : data.count === 0 ? (
        <EmptyState icon="mandi" title="Abhi koi bhav saved nahi hai">
          Mandi Bhav page par apni fasal search karein — AGMARKNET se latest bhav aa jayenge.
        </EmptyState>
      ) : (
        <>
          <div className="stats">
            <div className="stat">
              <span className="stat__label">Average</span>
              <strong className="stat__value">{inr(data.average_modal_price_per_quintal)}</strong>
              <span className="stat__hint">per quintal</span>
            </div>
            <div className="stat">
              <span className="stat__label">Highest</span>
              <strong className="stat__value">{inr(data.highest_modal_price_per_quintal)}</strong>
              <span className="stat__hint">best mandi</span>
            </div>
          </div>
          <div className="price-rows">
            {data.prices.slice(0, 4).map((p) => (
              <div className="price-row" key={p.id}>
                <span className="price-row__crop" aria-hidden="true">
                  {cropEmoji(p.crop_name)}
                </span>
                <span className="price-row__meta">
                  <b>
                    {p.crop_name}
                    {p.variety ? ` · ${p.variety}` : ''}
                  </b>
                  <small>
                    {p.mandi_name}, {p.district} · {shortDate(p.price_date)}
                  </small>
                </span>
                <span className="price-row__price">
                  {inr(p.modal_price_per_quintal)}
                  <small>/ quintal</small>
                </span>
              </div>
            ))}
          </div>
        </>
      )}
    </Panel>
  );
}

const URGENCY_COPY: Record<IrrigationResult['urgency'], { title: string; icon: IconName }> = {
  high: { title: 'Abhi sinchai karein', icon: 'alert' },
  moderate: { title: '24 ghante mein halki sinchai', icon: 'drop' },
  optimal: { title: 'Nami theek hai', icon: 'check' },
  low: { title: 'Baarish kaafi hai — sinchai rokein', icon: 'rain' },
};

function IrrigationCheck() {
  const [crop, setCrop] = useState('Wheat');
  const [moisture, setMoisture] = useState(30);
  const [temp, setTemp] = useState(30);
  const [rain, setRain] = useState(0);
  const [result, setResult] = useState<IrrigationResult | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    const ctrl = new AbortController();
    // Debounce slider drags so we send one request once the farmer stops moving.
    const id = window.setTimeout(() => {
      api
        .irrigationStatus({ crop_name: crop, soil_moisture: moisture, temperature_c: temp, rainfall_mm: rain }, ctrl.signal)
        .then((r) => {
          setResult(r);
          setError(null);
        })
        .catch((err: unknown) => {
          if (!(err instanceof DOMException && err.name === 'AbortError')) setError(err);
        });
    }, 250);
    return () => {
      window.clearTimeout(id);
      ctrl.abort();
    };
  }, [crop, moisture, temp, rain]);

  const copy = result ? URGENCY_COPY[result.urgency] : null;

  return (
    <Panel title="Sinchai Check" subtitle="Should I irrigate today?" icon="drop">
      <div className="irri">
        <Select label="Fasal" value={crop} onChange={(e) => setCrop(e.target.value)} options={CROP_OPTIONS} />
        <div className="slider-field">
          <div className="slider-field__top">
            <label htmlFor="irri-moisture">Mitti ki nami (soil moisture)</label>
            <output htmlFor="irri-moisture">{moisture}%</output>
          </div>
          <input id="irri-moisture" type="range" min={0} max={100} value={moisture} onChange={(e) => setMoisture(Number(e.target.value))} />
        </div>
        <div className="slider-field">
          <div className="slider-field__top">
            <label htmlFor="irri-temp">Taapmaan (temperature)</label>
            <output htmlFor="irri-temp">{temp}°C</output>
          </div>
          <input id="irri-temp" type="range" min={0} max={50} value={temp} onChange={(e) => setTemp(Number(e.target.value))} />
        </div>
        <div className="slider-field">
          <div className="slider-field__top">
            <label htmlFor="irri-rain">Pichhli baarish (recent rainfall)</label>
            <output htmlFor="irri-rain">{rain} mm</output>
          </div>
          <input id="irri-rain" type="range" min={0} max={60} value={rain} onChange={(e) => setRain(Number(e.target.value))} />
        </div>

        {error ? (
          <ErrorNotice error={error} />
        ) : result && copy ? (
          <div className={`irri-result irri-result--${result.urgency}`} aria-live="polite">
            <span className="irri-result__icon">
              <Icon name={copy.icon} size={24} />
            </span>
            <div>
              <p className="irri-result__title">
                {copy.title}
                {result.recommended_water_mm > 0 && ` · ${result.recommended_water_mm} mm`}
              </p>
              <p>{result.guidance}</p>
              <p className="small">Agla check: {result.next_check_hours} ghante baad</p>
            </div>
          </div>
        ) : (
          <Skeleton height="86px" />
        )}
      </div>
    </Panel>
  );
}

export function HomePage() {
  const { user } = useSession();
  const [{ g, today }] = useState(() => ({
    g: greeting(),
    today: new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' }),
  }));

  return (
    <>
      <section className="hero fade-in">
        <HeroFields />
        <div className="hero__body">
          <p className="hero__date">{today}</p>
          <h1 className="hero__title">
            {g.en}, <span>{user ? user.username : 'Kisan saathi'}</span>
          </h1>
          <p className="hero__text">
            Aapke khet ka digital saathi — bimari pehchaan, mandi bhav aur kheti ki planning, sab ek jagah.
          </p>
        </div>
        <div className="hero__actions">
          <Link to="/doctor" className="btn-pill btn-pill--sun">
            <Icon name="leaf" size={16} /> Fasal ki jaanch karein
          </Link>
          <Link to="/planner" className="btn-pill">
            <Icon name="planner" size={16} /> Khet plan banayein
          </Link>
        </div>
      </section>

      <div className="tiles">
        {TILES.map((t) => (
          <Link key={t.to} to={t.to} className={`tile tile--${t.tone}`}>
            <span className="tile__icon">
              <Icon name={t.icon} size={22} />
            </span>
            <span className="tile__title">
              {t.title}
              <small lang="hi">{t.hindi}</small>
            </span>
            <span className="tile__text">{t.text}</span>
            <Icon name="arrow" size={18} className="tile__arrow" />
          </Link>
        ))}
      </div>

      <div className="grid-2">
        <MandiSnapshot />
        <IrrigationCheck />
      </div>
    </>
  );
}
