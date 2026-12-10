/** Types mirroring the FastAPI schemas in src/api and src/modules (OpenAPI is the source of truth). */

export type Language = 'en' | 'hi';

export interface ApiEnvelope<T> {
  success: boolean;
  message?: string;
  data: T;
}

export interface ApiErrorBody {
  success: false;
  error: { code: string; message: string; details?: unknown; request_id?: string };
}

/* ---------- system ---------- */
export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  timestamp: string;
}

/* ---------- auth ---------- */
export type UserRole = 'farmer' | 'buyer' | 'admin';

export interface User {
  id: string;
  username: string;
  email: string | null;
  role: UserRole;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

/* ---------- disease ---------- */
export interface DiseaseAdvisory {
  display_name: string;
  is_healthy: boolean;
  summary: string;
  why_it_happened: string;
  actions: string[];
  prevention: string[];
  language: Language;
  source: string;
}

export interface DiseasePrediction {
  class: string;
  confidence: number;
}

export interface DiseaseDetectResult {
  filename: string | null;
  predicted_class: string;
  confidence: number;
  is_uncertain: boolean;
  top_k: DiseasePrediction[];
  advisory: DiseaseAdvisory;
  gradcam_base64: string | null;
}

/* ---------- yield / fertilizer / irrigation ---------- */
export type CropSeason = 'kharif' | 'rabi' | 'zaid' | 'perennial';

export interface YieldPredictRequest {
  crop_name: string;
  area_acres: number;
  season: CropSeason;
  soil_type: string;
  rainfall_mm: number;
  temperature_c: number;
  nitrogen_ppm: number;
  phosphorus_ppm: number;
  potassium_ppm: number;
  irrigation_available: boolean;
}

export interface YieldPredictResult {
  crop_name: string;
  area_acres: number;
  predicted_yield_quintals_per_acre: number;
  total_predicted_quintals: number;
  confidence_interval_quintals: [number, number];
  limiting_factors: string[];
  model_type: string;
}

export interface FertilizerRequest {
  crop_name: string;
  area_acres: number;
  soil_type: string;
  soil_ph: number;
  nitrogen_ppm: number;
  phosphorus_ppm: number;
  potassium_ppm: number;
  language: Language;
}

export interface FertilizerResult {
  crop_name: string;
  soil_status: string;
  ph_guidance: string;
  dosages: { product: string; kg_per_acre: number; total_kg: number }[];
  notes: string[];
  language: Language;
}

export type IrrigationUrgency = 'low' | 'optimal' | 'moderate' | 'high';

export interface IrrigationResult {
  crop_name: string;
  farm_id: number | null;
  soil_moisture_pct: number;
  temperature_c: number;
  rainfall_mm: number;
  urgency: IrrigationUrgency;
  irrigate_now: boolean;
  recommended_water_mm: number;
  next_check_hours: number;
  guidance: string;
}

/* ---------- profit ---------- */
export interface ProfitEstimateRequest {
  crop_name: string;
  area_acres: number;
  expected_yield_quintals_per_acre: number;
  market_price_per_quintal: number;
  seed_cost: number;
  fertilizer_cost: number;
  irrigation_cost: number;
  labor_cost: number;
  other_cost: number;
}

export interface ProfitEstimateResult {
  crop_name: string;
  area_acres: number;
  total_expected_quintals: number;
  gross_revenue_inr: number;
  total_cost_inr: number;
  net_profit_inr: number;
  profit_per_acre_inr: number;
  profit_margin_pct: number;
  roi_pct: number;
  breakeven_price_per_quintal_inr: number;
}

export interface ProfitScenario {
  yield_quintals: number;
  revenue_inr: number;
  cost_inr: number;
  profit_inr: number;
  roi_pct: number;
  profit_margin_pct: number;
  break_even_price_inr: number;
}

export interface ProfitCompareResult {
  crop_name: string;
  area_acres: number;
  traditional: ProfitScenario;
  ai_assisted: ProfitScenario;
  additional_profit_inr: number;
  assumptions: string[];
}

/* ---------- market ---------- */
export interface MarketPriceRead {
  id: number;
  crop_name: string;
  variety: string | null;
  state: string;
  district: string;
  mandi_name: string;
  min_price_per_quintal: number;
  max_price_per_quintal: number;
  modal_price_per_quintal: number;
  unit: string;
  price_date: string;
  source: string;
}

export interface MarketSummary {
  count: number;
  average_modal_price_per_quintal: number | null;
  highest_modal_price_per_quintal: number | null;
  lowest_modal_price_per_quintal: number | null;
  prices: MarketPriceRead[];
}

export interface MarketPriceRecord {
  id: number;
  crop: string;
  mandi: string;
  district: string;
  state: string;
  date: string;
  market_date: string;
  min_price: number | null;
  max_price: number | null;
  modal_price: number;
  unit: string;
  source: string;
  imported_at: string;
}

export type MarketSearchStatus = 'fresh' | 'cached' | 'stale' | 'no_data';

export interface MarketSearchResult {
  crop: string;
  state: string;
  district: string | null;
  market_date: string | null;
  imported_at: string | null;
  status: MarketSearchStatus;
  stale: boolean;
  message: string;
  records: MarketPriceRecord[];
}

export interface MarketAnalysis {
  crop: string;
  count: number;
  unit: string;
  comparison: { mandi: string; latest_date: string; latest_modal_price: number; unit: string }[];
  trend: { date: string; average_modal_price: number; observations: number }[];
  records: MarketPriceRecord[];
}
