import type { FormEvent } from 'react';
import { useState } from 'react';
import { Button, Input, Select } from '../components/common';
import { Icon } from '../components/app/Icon';
import { Badge, BarList, EmptyState, ErrorNotice, PageHeader, Panel, Stat } from '../components/app/ui';
import type { BadgeTone } from '../components/app/ui';
import { api } from '../lib/api';
import { CROP_OPTIONS, SEASONS, SOIL_TYPES } from '../lib/constants';
import { inr, num } from '../lib/format';
import { useSession } from '../lib/session';
import type {
  CropSeason,
  FertilizerResult,
  IrrigationResult,
  ProfitCompareResult,
  ProfitEstimateResult,
  YieldPredictResult,
} from '../lib/types';

type FormState = {
  crop: string;
  area: string;
  season: CropSeason;
  soil: string;
  ph: string;
  n: string;
  p: string;
  k: string;
  rainfall: string;
  temperature: string;
  moisture: string;
  irrigation: boolean;
  price: string;
  seed: string;
  fertilizer: string;
  irrigationCost: string;
  labour: string;
  other: string;
};

const INITIAL: FormState = {
  crop: 'Wheat',
  area: '2',
  season: 'rabi',
  soil: 'Alluvial_Soil',
  ph: '6.8',
  n: '85',
  p: '30',
  k: '120',
  rainfall: '650',
  temperature: '24',
  moisture: '32',
  irrigation: true,
  price: '2425',
  seed: '4000',
  fertilizer: '6500',
  irrigationCost: '2500',
  labour: '9000',
  other: '2000',
};

type Results = {
  yield: PromiseSettledResult<YieldPredictResult>;
  fertilizer: PromiseSettledResult<FertilizerResult>;
  irrigation: PromiseSettledResult<IrrigationResult>;
  profit?: PromiseSettledResult<ProfitEstimateResult>;
  compare?: PromiseSettledResult<ProfitCompareResult>;
};

const URGENCY: Record<IrrigationResult['urgency'], BadgeTone> = { high: 'red', moderate: 'amber', optimal: 'blue', low: 'blue' };

const n = (v: string) => Number(v);

function validate(f: FormState): string | null {
  const positive: [string, string][] = [
    [f.area, 'Area'],
    [f.price, 'Mandi price'],
  ];
  for (const [v, label] of positive) if (!(n(v) > 0)) return `${label} 0 se zyada hona chahiye.`;
  const nonNeg = [f.n, f.p, f.k, f.rainfall, f.seed, f.fertilizer, f.irrigationCost, f.labour, f.other];
  if (nonNeg.some((v) => v === '' || n(v) < 0 || Number.isNaN(n(v)))) return 'Sabhi values 0 ya usse zyada honi chahiye.';
  if (n(f.ph) < 3 || n(f.ph) > 10) return 'Soil pH 3 aur 10 ke beech hona chahiye.';
  if (n(f.moisture) > 100) return 'Mitti ki nami 0–100% ke beech honi chahiye.';
  return null;
}

function Failed({ result }: { result: PromiseSettledResult<unknown> }) {
  return result.status === 'rejected' ? <ErrorNotice error={result.reason} /> : null;
}

function YieldPanel({ data }: { data: YieldPredictResult }) {
  const [lo, hi] = data.confidence_interval_quintals;
  const spread = hi - lo || 1;
  const pos = ((data.total_predicted_quintals - lo) / spread) * 100;
  return (
    <Panel title="Upaj ka andaza" subtitle="Expected harvest" icon="planner" tone="leaf">
      <div className="stats">
        <Stat label="Kul upaj" value={`${num(data.total_predicted_quintals)} q`} hint={`${num(data.area_acres)} acre mein`} />
        <Stat label="Prati acre" value={`${num(data.predicted_yield_quintals_per_acre)} q`} hint="quintal / acre" />
      </div>
      <div className="ci-bar" role="img" aria-label={`Likely range ${num(lo)} to ${num(hi)} quintals`}>
        <span className="ci-bar__mark" style={{ left: `${pos}%` }} />
      </div>
      <div className="ci-legend">
        <span>{num(lo)} q</span>
        <span>likely range</span>
        <span>{num(hi)} q</span>
      </div>
      <h3 className="form-section-title" style={{ marginTop: '1.2rem' }}>
        Kami ke kaaran · Limiting factors
      </h3>
      {data.limiting_factors.length ? (
        <ul className="list-clean list-check" style={{ marginTop: '0.6rem' }}>
          {data.limiting_factors.map((f) => (
            <li key={f}>
              <Icon name="alert" size={16} style={{ color: 'var(--sun-600)' }} />
              <span>{f}</span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="small muted">Koi badi kami nahi mili — mitti aur mausam anukool hain.</p>
      )}
    </Panel>
  );
}

function ProfitPanel({ data, compare }: { data: ProfitEstimateResult; compare?: ProfitCompareResult }) {
  const profitable = data.net_profit_inr >= 0;
  return (
    <Panel title="Munafa" subtitle="Revenue, cost and profit" icon="coins" tone="sun">
      <BarList
        items={[
          { label: 'Kul kamai (revenue)', value: data.gross_revenue_inr, tone: 'leaf' },
          { label: 'Kul kharcha (cost)', value: data.total_cost_inr, tone: 'soil' },
          { label: 'Shuddh munafa (net profit)', value: data.net_profit_inr, tone: profitable ? 'sun' : 'red' },
        ]}
        format={inr}
      />
      <dl className="kv" style={{ marginTop: '1rem' }}>
        <dt>Munafa prati acre</dt>
        <dd>{inr(data.profit_per_acre_inr)}</dd>
        <dt>Profit margin</dt>
        <dd>{num(data.profit_margin_pct)}%</dd>
        <dt>Break-even bhav</dt>
        <dd>{inr(data.breakeven_price_per_quintal_inr)} / q</dd>
      </dl>
      {compare && (
        <>
          <h3 className="form-section-title" style={{ marginTop: '1.25rem' }}>
            KrishiSathi ke saath · With AI advisory
          </h3>
          <div className="compare" style={{ marginTop: '0.6rem' }}>
            <div className="compare__col">
              <h3>Paramparik</h3>
              <strong>{inr(compare.traditional.profit_inr)}</strong>
              <p className="small muted" style={{ margin: '0.2rem 0 0' }}>
                ROI {num(compare.traditional.roi_pct)}%
              </p>
            </div>
            <div className="compare__col compare__col--ai">
              <h3>AI-assisted</h3>
              <strong style={{ color: 'var(--leaf-600)' }}>{inr(compare.ai_assisted.profit_inr)}</strong>
              <p className="small muted" style={{ margin: '0.2rem 0 0' }}>
                +{inr(compare.additional_profit_inr)} extra
              </p>
            </div>
          </div>
          <p className="small muted" style={{ marginBottom: 0 }}>
            {compare.assumptions[0]}
          </p>
        </>
      )}
    </Panel>
  );
}

function FertilizerPanel({ data }: { data: FertilizerResult }) {
  return (
    <Panel title="Khaad ki salah" subtitle="Fertilizer plan for your soil" icon="flask" lang={data.language === 'hi' ? 'hi' : undefined}>
      <p style={{ margin: '0 0 0.4rem', fontWeight: 700 }}>{data.soil_status}</p>
      <p className="small muted" style={{ marginTop: 0 }}>
        {data.ph_guidance}
      </p>
      <div className="table-wrap">
        <table className="table dose-table">
          <thead>
            <tr>
              <th>Khaad</th>
              <th className="num">kg / acre</th>
              <th className="num">Kul kg</th>
            </tr>
          </thead>
          <tbody>
            {data.dosages.map((d) => (
              <tr key={d.product}>
                <td>{d.product}</td>
                <td className="num">{num(d.kg_per_acre)}</td>
                <td className="num">
                  <b>{num(d.total_kg)}</b>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data.notes.length > 0 && (
        <ul className="list-clean list-check small" style={{ marginTop: '0.9rem' }}>
          {data.notes.map((note) => (
            <li key={note}>
              <Icon name="check" size={15} />
              <span>{note}</span>
            </li>
          ))}
        </ul>
      )}
    </Panel>
  );
}

function IrrigationPanel({ data }: { data: IrrigationResult }) {
  return (
    <Panel
      title="Sinchai"
      subtitle="Irrigation status right now"
      icon="drop"
      action={<Badge tone={URGENCY[data.urgency]}>{data.irrigate_now ? 'Sinchai karein' : 'Abhi zaroorat nahi'}</Badge>}
    >
      <div className="stats">
        <Stat label="Paani" value={`${num(data.recommended_water_mm)} mm`} hint="recommended" />
        <Stat label="Agla check" value={`${data.next_check_hours} h`} hint="ghante baad" />
      </div>
      <p className="small" style={{ marginBottom: 0 }}>
        {data.guidance}
      </p>
    </Panel>
  );
}

export function PlannerPage() {
  const { language } = useSession();
  const [form, setForm] = useState<FormState>(INITIAL);
  const [busy, setBusy] = useState(false);
  const [priceBusy, setPriceBusy] = useState(false);
  const [priceNote, setPriceNote] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [results, setResults] = useState<Results | null>(null);

  const set = <K extends keyof FormState>(key: K) => (value: FormState[K]) => setForm((f) => ({ ...f, [key]: value }));
  const text = (key: keyof FormState) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  const fetchMandiPrice = async () => {
    setPriceBusy(true);
    setPriceNote(null);
    try {
      const summary = await api.marketSummary({ crop_name: form.crop, limit: 50 });
      if (summary.average_modal_price_per_quintal) {
        set('price')(String(Math.round(summary.average_modal_price_per_quintal)));
        setPriceNote(`${summary.count} saved mandi price(s) ka average lagaya gaya.`);
      } else {
        setPriceNote(`${form.crop} ka koi saved bhav nahi hai — Mandi Bhav page se search karein.`);
      }
    } catch (err) {
      setPriceNote(err instanceof Error ? err.message : 'Bhav nahi mil paaya.');
    } finally {
      setPriceBusy(false);
    }
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const problem = validate(form);
    if (problem) {
      setError(new Error(problem));
      return;
    }
    setError(null);
    setBusy(true);
    const area = n(form.area);
    const soil = { nitrogen_ppm: n(form.n), phosphorus_ppm: n(form.p), potassium_ppm: n(form.k) };

    const [yieldR, fertR, irriR] = await Promise.allSettled([
      api.predictYield({
        crop_name: form.crop,
        area_acres: area,
        season: form.season,
        soil_type: form.soil,
        rainfall_mm: n(form.rainfall),
        temperature_c: n(form.temperature),
        irrigation_available: form.irrigation,
        ...soil,
      }),
      api.recommendFertilizer({ crop_name: form.crop, area_acres: area, soil_type: form.soil, soil_ph: n(form.ph), language, ...soil }),
      api.irrigationStatus({
        crop_name: form.crop,
        soil_moisture: n(form.moisture),
        temperature_c: n(form.temperature),
      }),
    ]);

    const next: Results = { yield: yieldR, fertilizer: fertR, irrigation: irriR };
    if (yieldR.status === 'fulfilled') {
      // Profit uses the model's predicted yield so all numbers on the page agree.
      const perAcre = yieldR.value.predicted_yield_quintals_per_acre;
      const [profitR, compareR] = await Promise.allSettled([
        api.estimateProfit({
          crop_name: form.crop,
          area_acres: area,
          expected_yield_quintals_per_acre: perAcre,
          market_price_per_quintal: n(form.price),
          seed_cost: n(form.seed),
          fertilizer_cost: n(form.fertilizer),
          irrigation_cost: n(form.irrigationCost),
          labor_cost: n(form.labour),
          other_cost: n(form.other),
        }),
        api.compareProfit({
          crop_name: form.crop,
          area_acres: area,
          yield_quintals_per_acre: perAcre,
          price_per_quintal_inr: n(form.price),
          costs: {
            seed: n(form.seed),
            fertilizer: n(form.fertilizer),
            irrigation: n(form.irrigationCost),
            labour: n(form.labour),
            other: n(form.other),
          },
        }),
      ]);
      next.profit = profitR;
      next.compare = compareR;
    }
    setResults(next);
    setBusy(false);
    if (window.matchMedia('(max-width: 1080px)').matches) {
      document.getElementById('planner-results')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const y = results?.yield.status === 'fulfilled' ? results.yield.value : null;
  const profit = results?.profit?.status === 'fulfilled' ? results.profit.value : null;
  const compare = results?.compare?.status === 'fulfilled' ? results.compare.value : undefined;

  return (
    <>
      <PageHeader
        eyebrow="Season planning"
        title="Khet Planner"
        hindi="खेत योजना"
        description="Apne khet ki jaankari bharein — upaj, khaad, sinchai aur munafe ka poora hisaab ek saath milega."
      />

      <div className="split">
        <Panel title="Khet ki jaankari" subtitle="Your farm details" icon="planner">
          <form className="form-grid" onSubmit={submit} noValidate>
            <p className="form-section-title">Fasal</p>
            <div className="span-2">
              <Select label="Fasal (crop)" value={form.crop} onChange={text('crop')} options={CROP_OPTIONS} />
            </div>
            <Input label="Area (acre)" type="number" min="0.1" step="0.1" value={form.area} onChange={text('area')} />
            <Select
              label="Mausam (season)"
              value={form.season}
              onChange={(e) => set('season')(e.target.value as CropSeason)}
              options={SEASONS}
            />

            <p className="form-section-title">Mitti (soil test)</p>
            <Select label="Mitti ka prakar" value={form.soil} onChange={text('soil')} options={SOIL_TYPES} />
            <Input label="pH" type="number" step="0.1" min="3" max="10" value={form.ph} onChange={text('ph')} />
            <Input label="Nitrogen (N) ppm" type="number" min="0" value={form.n} onChange={text('n')} />
            <Input label="Phosphorus (P) ppm" type="number" min="0" value={form.p} onChange={text('p')} />
            <Input label="Potassium (K) ppm" type="number" min="0" value={form.k} onChange={text('k')} />
            <Input label="Mitti ki nami (%)" type="number" min="0" max="100" value={form.moisture} onChange={text('moisture')} />

            <p className="form-section-title">Mausam (weather)</p>
            <Input label="Baarish (mm / season)" type="number" min="0" value={form.rainfall} onChange={text('rainfall')} />
            <Input label="Taapmaan (°C)" type="number" value={form.temperature} onChange={text('temperature')} />
            <label className="check span-2">
              <input type="checkbox" checked={form.irrigation} onChange={(e) => set('irrigation')(e.target.checked)} />
              Sinchai ki suvidha hai (irrigation available)
            </label>

            <p className="form-section-title">Kharcha aur bhav (₹)</p>
            <div className="span-2">
              <Input label="Mandi bhav (₹ / quintal)" type="number" min="0" value={form.price} onChange={text('price')} />
              <button type="button" className="chip" style={{ marginTop: '0.5rem' }} onClick={fetchMandiPrice} disabled={priceBusy}>
                {priceBusy ? 'Bhav la rahe hain…' : '↻ Saved mandi bhav use karein'}
              </button>
              {priceNote && <p className="small muted" style={{ margin: '0.35rem 0 0' }}>{priceNote}</p>}
            </div>
            <Input label="Beej (seed)" type="number" min="0" value={form.seed} onChange={text('seed')} />
            <Input label="Khaad (fertilizer)" type="number" min="0" value={form.fertilizer} onChange={text('fertilizer')} />
            <Input label="Sinchai (irrigation)" type="number" min="0" value={form.irrigationCost} onChange={text('irrigationCost')} />
            <Input label="Mazdoori (labour)" type="number" min="0" value={form.labour} onChange={text('labour')} />
            <Input label="Anya (other)" type="number" min="0" value={form.other} onChange={text('other')} />

            <div className="span-2" style={{ marginTop: '0.5rem' }}>
              {error ? <ErrorNotice error={error} /> : null}
              <Button type="submit" size="lg" fullWidth isLoading={busy} leftIcon={<Icon name="spark" size={18} />} style={{ marginTop: error ? '0.75rem' : 0 }}>
                Plan banayein
              </Button>
            </div>
          </form>
        </Panel>

        <div className="planner-results" id="planner-results" style={{ opacity: busy ? 0.55 : 1, transition: 'opacity .2s' }}>
          {!results ? (
            <Panel>
              <EmptyState icon="planner" title="Aapka khet plan yahan aayega">
                Form mein apne khet ki jaankari bharein aur “Plan banayein” dabayein. Sample values pehle se bhari hain —
                seedha try kar sakte hain.
              </EmptyState>
            </Panel>
          ) : (
            <div className="planner-results fade-in">
              {y && profit && (
                <div className="stats stats--4">
                  <Stat label="Kul upaj" value={`${num(y.total_predicted_quintals)} q`} hint="expected harvest" />
                  <Stat
                    label="Shuddh munafa"
                    value={inr(profit.net_profit_inr)}
                    hint="net profit"
                    emphasis={profit.net_profit_inr >= 0 ? 'good' : 'bad'}
                  />
                  <Stat label="ROI" value={`${num(profit.roi_pct)}%`} hint="return on cost" />
                  <Stat label="Break-even" value={inr(profit.breakeven_price_per_quintal_inr)} hint="min. bhav / quintal" />
                </div>
              )}

              <div className="grid-2">
                {y ? <YieldPanel data={y} /> : <Failed result={results.yield} />}
                {profit ? (
                  <ProfitPanel data={profit} compare={compare} />
                ) : results.profit ? (
                  <Failed result={results.profit} />
                ) : null}
              </div>
              <div className="grid-2">
                {results.fertilizer.status === 'fulfilled' ? (
                  <FertilizerPanel data={results.fertilizer.value} />
                ) : (
                  <Failed result={results.fertilizer} />
                )}
                {results.irrigation.status === 'fulfilled' ? (
                  <IrrigationPanel data={results.irrigation.value} />
                ) : (
                  <Failed result={results.irrigation} />
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
