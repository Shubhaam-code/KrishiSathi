import type { FormEvent } from 'react';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Button, Input, Select, Skeleton } from '../components/common';
import { Icon } from '../components/app/Icon';
import { Badge, BarList, EmptyState, ErrorNotice, PageHeader, Panel, Stat } from '../components/app/ui';
import type { BadgeTone } from '../components/app/ui';
import { api } from '../lib/api';
import { STATES } from '../lib/constants';
import { inr, shortDate } from '../lib/format';
import type { MarketAnalysis, MarketPriceRecord, MarketSearchResult, MarketSearchStatus } from '../lib/types';

const STATUS: Record<MarketSearchStatus, { tone: BadgeTone; label: string }> = {
  fresh: { tone: 'green', label: 'Live · AGMARKNET' },
  cached: { tone: 'blue', label: 'Recently fetched' },
  stale: { tone: 'amber', label: 'Purana data' },
  no_data: { tone: 'neutral', label: 'Data nahi mila' },
};

// Combos that AGMARKNET reports reliably; crop names use AGMARKNET's spelling (e.g. "Soyabean").
const QUICK = [
  { crop: 'Wheat', state: 'Madhya Pradesh' },
  { crop: 'Soyabean', state: 'Madhya Pradesh' },
  { crop: 'Onion', state: 'Maharashtra' },
  { crop: 'Tomato', state: 'Maharashtra' },
  { crop: 'Cotton', state: 'Gujarat' },
  { crop: 'Mustard', state: 'Rajasthan' },
];

const MANDI_CROPS = ['Wheat', 'Soyabean', 'Onion', 'Tomato', 'Potato', 'Cotton', 'Mustard', 'Maize', 'Rice', 'Gram', 'Garlic'];

type Query = { crop: string; state: string; district: string };
type SortKey = 'price' | 'mandi' | 'district';

/** Histogram of modal prices across mandis — useful when only one day of data exists. */
function PriceDistribution({ records }: { records: MarketPriceRecord[] }) {
  const prices = records.map((r) => r.modal_price);
  const min = Math.min(...prices);
  const max = Math.max(...prices);
  const BINS = 6;
  const width = (max - min) / BINS || 1;
  const bins = Array.from({ length: BINS }, (_, i) => ({ from: min + i * width, count: 0 }));
  for (const p of prices) bins[Math.min(BINS - 1, Math.floor((p - min) / width))].count += 1;
  const peak = Math.max(...bins.map((b) => b.count), 1);
  const busiest = bins.reduce((a, b) => (b.count > a.count ? b : a));
  return (
    <div>
      <div className="histo" role="img" aria-label="Number of mandis in each price band">
        {bins.map((b) => (
          <div key={b.from} className="histo__col" title={`${inr(b.from)} – ${inr(b.from + width)}: ${b.count} mandis`}>
            <span className="histo__count">{b.count || ''}</span>
            <div className="histo__bar" style={{ height: `${Math.max(3, (b.count / peak) * 100)}%` }} />
          </div>
        ))}
      </div>
      <div className="ci-legend">
        <span>{inr(min)}</span>
        <span>{inr(max)}</span>
      </div>
      <p className="small muted" style={{ marginBottom: 0 }}>
        Zyaadatar mandiyon ({busiest.count}) mein bhav {inr(busiest.from)} – {inr(busiest.from + width)} ke beech hai.
      </p>
    </div>
  );
}

function TrendChart({ points }: { points: MarketAnalysis['trend'] }) {
  const W = 600;
  const H = 140;
  const P = 12;
  const values = points.map((p) => p.average_modal_price);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const xy = points.map((p, i) => [
    P + (i / (points.length - 1)) * (W - 2 * P),
    H - P - ((p.average_modal_price - min) / span) * (H - 2 * P),
  ]);
  const line = xy.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  const area = `${line} L ${xy[xy.length - 1][0]} ${H} L ${xy[0][0]} ${H} Z`;
  return (
    <>
      <svg className="trend" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" role="img" aria-label="Average modal price trend">
        <defs>
          <linearGradient id="trend-fill" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="var(--sun-400)" stopOpacity="0.45" />
            <stop offset="1" stopColor="var(--sun-400)" stopOpacity="0" />
          </linearGradient>
        </defs>
        <path d={area} fill="url(#trend-fill)" />
        <path d={line} fill="none" stroke="var(--sun-600)" strokeWidth="2.5" vectorEffect="non-scaling-stroke" />
      </svg>
      <div className="ci-legend">
        <span>{shortDate(points[0].date)}</span>
        <span>
          {inr(min)} – {inr(max)}
        </span>
        <span>{shortDate(points[points.length - 1].date)}</span>
      </div>
    </>
  );
}

function PriceTable({ records }: { records: MarketPriceRecord[] }) {
  const [filter, setFilter] = useState('');
  const [sort, setSort] = useState<{ key: SortKey; dir: 1 | -1 }>({ key: 'price', dir: -1 });

  const rows = useMemo(() => {
    const f = filter.trim().toLowerCase();
    const list = f
      ? records.filter((r) => `${r.mandi} ${r.district}`.toLowerCase().includes(f))
      : [...records];
    list.sort((a, b) => {
      if (sort.key === 'price') return (a.modal_price - b.modal_price) * sort.dir;
      return a[sort.key].localeCompare(b[sort.key]) * sort.dir;
    });
    return list;
  }, [records, filter, sort]);

  const header = (key: SortKey, label: string, numeric = false) => (
    <th className={numeric ? 'num' : undefined} aria-sort={sort.key === key ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}>
      <button type="button" onClick={() => setSort((s) => ({ key, dir: s.key === key ? (-s.dir as 1 | -1) : key === 'price' ? -1 : 1 }))}>
        {label}
        {sort.key === key && <span aria-hidden="true">{sort.dir === 1 ? '↑' : '↓'}</span>}
      </button>
    </th>
  );

  return (
    <Panel
      title="Sabhi mandiyan"
      subtitle={`${rows.length} of ${records.length} mandis`}
      icon="mandi"
      action={
        <Input
          aria-label="Filter mandis"
          placeholder="Mandi ya zila khojein…"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        />
      }
    >
      <div className="table-wrap" style={{ maxHeight: 440 }}>
        <table className="table">
          <thead>
            <tr>
              {header('mandi', 'Mandi')}
              {header('district', 'District')}
              <th>Date</th>
              <th className="num">Min</th>
              <th className="num">Max</th>
              {header('price', 'Modal price', true)}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.mandi}</td>
                <td>{r.district}</td>
                <td>{shortDate(r.market_date)}</td>
                <td className="num">{inr(r.min_price)}</td>
                <td className="num">{inr(r.max_price)}</td>
                <td className="num">
                  <b>{inr(r.modal_price)}</b>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <EmptyState icon="search" title="Is filter se koi mandi nahi mili" />}
      </div>
    </Panel>
  );
}

export function MandiPage() {
  const [form, setForm] = useState<Query>({ crop: 'Wheat', state: 'Madhya Pradesh', district: '' });
  const [busy, setBusy] = useState(true); // initial load starts immediately
  const [error, setError] = useState<unknown>(null);
  const [search, setSearch] = useState<MarketSearchResult | null>(null);
  const [analysis, setAnalysis] = useState<MarketAnalysis | null>(null);

  /** Callers set `busy`/clear `error` first; this only performs the requests. */
  const run = useCallback(async (q: Query) => {
    try {
      const district = q.district.trim() || undefined;
      // Search first: it imports fresh AGMARKNET rows when the local copy is stale.
      const s = await api.searchPrices({ crop: q.crop.trim(), state: q.state, district: district ?? null });
      setSearch(s);
      setAnalysis(s.records.length ? await api.analyzePrices({ crop: q.crop.trim(), state: q.state, district }) : null);
    } catch (err) {
      setError(err);
      setSearch(null);
      setAnalysis(null);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    // Initial load. `run` only sets state after awaiting the network, never synchronously.
    // eslint-disable-next-line react/set-state-in-effect
    void run({ crop: 'Wheat', state: 'Madhya Pradesh', district: '' });
  }, [run]);

  const start = (q: Query) => {
    setBusy(true);
    setError(null);
    void run(q);
  };

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (form.crop.trim().length < 2) {
      setError(new Error('Fasal ka naam likhein (kam se kam 2 akshar).'));
      return;
    }
    start(form);
  };

  const quick = (q: { crop: string; state: string }) => {
    const next = { ...q, district: '' };
    setForm(next);
    start(next);
  };

  const records = useMemo(() => search?.records ?? [], [search]);
  const stats = useMemo(() => {
    if (!records.length) return null;
    const sorted = [...records].sort((a, b) => b.modal_price - a.modal_price);
    const avg = records.reduce((s, r) => s + r.modal_price, 0) / records.length;
    return { avg, top: sorted[0], bottom: sorted[sorted.length - 1] };
  }, [records]);

  const topMandis = useMemo(
    () =>
      [...(analysis?.comparison ?? [])]
        .sort((a, b) => b.latest_modal_price - a.latest_modal_price)
        .slice(0, 8)
        .map((c, i) => ({ label: c.mandi, value: c.latest_modal_price, tone: (i === 0 ? 'leaf' : 'sun') as 'leaf' | 'sun' })),
    [analysis],
  );

  return (
    <>
      <PageHeader
        eyebrow="Market intelligence"
        title="Mandi Bhav"
        hindi="मंडी भाव"
        description="Sarkari AGMARKNET portal se aaj ke bhav. Apni fasal aur rajya chunein, aur dekhein kis mandi mein sabse achha daam mil raha hai."
      />

      <Panel>
        <form className="search-bar" onSubmit={submit}>
          <Input
            label="Fasal (crop)"
            list="crop-list"
            value={form.crop}
            onChange={(e) => setForm({ ...form, crop: e.target.value })}
            required
          />
          <datalist id="crop-list">
            {MANDI_CROPS.map((c) => (
              <option key={c} value={c} />
            ))}
          </datalist>
          <Select
            label="Rajya (state)"
            value={form.state}
            onChange={(e) => setForm({ ...form, state: e.target.value })}
            options={STATES.map((s) => ({ value: s, label: s }))}
          />
          <Input
            label="Zila (district) · optional"
            placeholder="e.g. Indore"
            value={form.district}
            onChange={(e) => setForm({ ...form, district: e.target.value })}
          />
          <Button type="submit" size="lg" isLoading={busy} leftIcon={<Icon name="search" size={18} />}>
            Bhav dekhein
          </Button>
        </form>
        <div className="chips" style={{ marginTop: '0.9rem' }}>
          {QUICK.map((q) => (
            <button key={`${q.crop}-${q.state}`} type="button" className="chip" onClick={() => quick(q)} disabled={busy}>
              {q.crop} · {q.state}
            </button>
          ))}
        </div>
      </Panel>

      {error ? <ErrorNotice error={error} onRetry={() => start(form)} /> : null}

      {busy && !search ? (
        <div className="grid-3">
          {[0, 1, 2].map((i) => (
            <Skeleton key={i} height="96px" />
          ))}
        </div>
      ) : search ? (
        <div className="planner-results fade-in" style={{ opacity: busy ? 0.55 : 1, transition: 'opacity .2s' }}>
          <div className="toolbar" style={{ margin: 0 }}>
            <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <Badge tone={STATUS[search.status].tone}>{STATUS[search.status].label}</Badge>
              <span className="small muted">{search.message}</span>
            </div>
            {search.imported_at && (
              <span className="small muted">
                Updated {new Date(search.imported_at).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })}
              </span>
            )}
          </div>

          {!stats ? (
            <Panel>
              <EmptyState icon="mandi" title={`${search.crop} ka bhav ${search.state} mein nahi mila`}>
                AGMARKNET par aaj ki report shayad abhi aayi nahi hai. Doosra rajya ya fasal try karein.
              </EmptyState>
            </Panel>
          ) : (
            <>
              <div className="stats">
                <Stat label="Average bhav" value={inr(stats.avg)} hint={`${records.length} mandis · per quintal`} />
                <Stat label="Sabse zyada" value={inr(stats.top.modal_price)} hint={`${stats.top.mandi}, ${stats.top.district}`} emphasis="good" />
                <Stat label="Sabse kam" value={inr(stats.bottom.modal_price)} hint={`${stats.bottom.mandi}, ${stats.bottom.district}`} />
                <Stat
                  label="Antar (spread)"
                  value={inr(stats.top.modal_price - stats.bottom.modal_price)}
                  hint="best vs lowest mandi"
                />
              </div>

              <div className="grid-2">
                <Panel title="Top mandiyan" subtitle="Latest modal price, per quintal" icon="coins" tone="sun">
                  {topMandis.length ? <BarList items={topMandis} format={inr} highlightFirst /> : <Skeleton height="200px" />}
                </Panel>
                {analysis && analysis.trend.length >= 2 ? (
                  <Panel title="Bhav ka trend" subtitle="Average modal price over time" icon="mandi">
                    <TrendChart points={analysis.trend} />
                  </Panel>
                ) : (
                  <Panel
                    title="Bhav ka bantwara"
                    subtitle={`Price spread across mandis · ${shortDate(records[0].market_date)}`}
                    icon="mandi"
                  >
                    <PriceDistribution records={records} />
                  </Panel>
                )}
              </div>

              <PriceTable records={records} />
            </>
          )}
        </div>
      ) : null}
    </>
  );
}
