import { useEffect, useMemo, useState } from 'react';
import './dashboard.css';

type ApiEnvelope<T> = { success: boolean; data: T };
type YieldData = { crop_name: string; total_predicted_quintals: number; predicted_yield_quintals_per_acre: number };
type MarketData = { crop_name: string; mandi_name: string; modal_price_per_quintal: number; state: string; district: string };
type MarketSummary = { prices: MarketData[] };
type ProfitData = { crop_name: string; gross_revenue_inr: number; total_cost_inr: number; net_profit_inr: number; roi_pct: number };
const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1';
const money = (value: number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value);

export function AnalyticsDashboard() {
  const [yieldData, setYieldData] = useState<YieldData | null>(null);
  const [market, setMarket] = useState<MarketData[]>([]);
  const [profit, setProfit] = useState<ProfitData | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [y, m, p] = await Promise.all([
          fetch(`${API}/yield/predict`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ crop_name: 'Wheat', area_acres: 4 }) }),
          fetch(`${API}/market/prices?crop_name=Wheat`),
          fetch(`${API}/profit/estimate`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ crop_name: 'Wheat', area_acres: 4, expected_yield_quintals_per_acre: 18.5, market_price_per_quintal: 2400, seed_cost: 4000, fertilizer_cost: 6500, irrigation_cost: 2500, labor_cost: 9000, other_cost: 2000 }) }),
        ]);
        if (!y.ok || !m.ok || !p.ok) throw new Error('One or more analytics endpoints are unavailable. Check that the API is running.');
        const [yd, md, pd] = await Promise.all([y.json(), m.json(), p.json()]) as [ApiEnvelope<YieldData>, ApiEnvelope<MarketSummary>, ApiEnvelope<ProfitData>];
        setYieldData(yd.data); setMarket(Array.isArray(md.data?.prices) ? md.data.prices : []); setProfit(pd.data);
      } catch (e) { setError(e instanceof Error ? e.message : 'Unable to load analytics.'); }
      finally { setLoading(false); }
    };
    void load();
  }, []);

  const chart = useMemo(() => {
    const values = profit ? [profit.gross_revenue_inr, profit.total_cost_inr, profit.net_profit_inr] : [];
    const max = Math.max(...values, 1);
    return values.map((value) => Math.max(3, value / max * 100));
  }, [profit]);

  const exportCsv = () => {
    const rows = [['Metric', 'Value'], ['Crop', profit?.crop_name ?? 'Wheat'], ['Total predicted yield (quintals)', String(yieldData?.total_predicted_quintals ?? '')], ['Gross revenue (INR)', String(profit?.gross_revenue_inr ?? '')], ['Cultivation cost (INR)', String(profit?.total_cost_inr ?? '')], ['Net profit (INR)', String(profit?.net_profit_inr ?? '')], ['ROI (%)', String(profit?.roi_pct ?? '')]];
    const csv = rows.map((row) => row.map((v) => `"${v.replaceAll('"', '""')}"`).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' })); const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'krishisathi-analytics.csv'; anchor.click(); URL.revokeObjectURL(url);
  };

  return <section className="ks-dashboard" aria-labelledby="ks-dashboard-title">
    <div className="ks-dashboard-heading"><div><p className="ks-eyebrow">FARM PERFORMANCE</p><h2 id="ks-dashboard-title">Analytics dashboard</h2><p>Yield, mandi prices and cultivation economics at a glance.</p></div><button className="ks-export" onClick={exportCsv} disabled={loading}>Export CSV</button></div>
    {loading && <p role="status">Loading live analytics…</p>}{error && <p className="ks-error" role="alert">{error}</p>}
    <div className="ks-metrics">
      <article><span>Predicted harvest</span><strong>{yieldData ? `${yieldData.total_predicted_quintals.toFixed(1)} q` : '—'}</strong><small>{yieldData ? `${yieldData.predicted_yield_quintals_per_acre.toFixed(1)} q / acre` : 'Waiting for API'}</small></article>
      <article><span>Gross revenue</span><strong>{profit ? money(profit.gross_revenue_inr) : '—'}</strong><small>Estimated sales value</small></article>
      <article><span>Net profit</span><strong>{profit ? money(profit.net_profit_inr) : '—'}</strong><small>{profit ? `ROI ${profit.roi_pct.toFixed(1)}%` : 'After cultivation costs'}</small></article>
    </div>
    <div className="ks-dashboard-panels"><article className="ks-panel"><h3>Revenue &amp; cost comparison</h3><div className="ks-bars">{['Revenue', 'Cost', 'Net profit'].map((label, i) => <div className="ks-bar-row" key={label}><span>{label}</span><div className="ks-bar-track"><div className="ks-bar" style={{ width: `${chart[i] ?? 0}%` }} /></div><b>{profit ? money([profit.gross_revenue_inr, profit.total_cost_inr, profit.net_profit_inr][i]) : '—'}</b></div>)}</div></article>
    <article className="ks-panel"><h3>Market price feed</h3>{market.length ? <ul className="ks-market-list">{market.slice(0, 5).map((item, i) => <li key={i}><span>{`${item.crop_name} · ${item.mandi_name}`}</span><b>{money(Number(item.modal_price_per_quintal ?? 0))}/q</b></li>)}</ul> : <p className="ks-muted">Market prices appear when the API returns available mandi data.</p>}</article></div>
  </section>;
}
