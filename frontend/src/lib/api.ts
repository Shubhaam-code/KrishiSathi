import type {
  ApiEnvelope,
  DiseaseDetectResult,
  FertilizerRequest,
  FertilizerResult,
  HealthStatus,
  IrrigationResult,
  Language,
  MarketAnalysis,
  MarketSearchResult,
  MarketSummary,
  ProfitCompareResult,
  ProfitEstimateRequest,
  ProfitEstimateResult,
  TokenResponse,
  User,
  YieldPredictRequest,
  YieldPredictResult,
} from './types';

/** Base URL for the versioned backend API. In dev, Vite proxies /api to the FastAPI server. */
export const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? '/api/v1';

const TOKEN_KEY = 'krishisathi.token';

/** Fired when the server rejects our token, so the session can log out and show the login page. */
export const UNAUTHORIZED_EVENT = 'krishisathi:unauthorized';

export const tokenStore = {
  get(): string | null {
    try {
      return localStorage.getItem(TOKEN_KEY);
    } catch {
      return null;
    }
  },
  set(token: string | null) {
    try {
      if (token) localStorage.setItem(TOKEN_KEY, token);
      else localStorage.removeItem(TOKEN_KEY);
    } catch {
      /* storage unavailable (private mode) — token lives only in memory for this tab */
    }
  },
};

/** Error raised for any non-2xx response, normalised from the backend's error envelope. */
export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

type Query = Record<string, string | number | boolean | null | undefined>;

interface RequestOptions {
  method?: 'GET' | 'POST';
  query?: Query;
  json?: unknown;
  form?: FormData;
  signal?: AbortSignal;
}

function buildUrl(path: string, query?: Query): string {
  const url = `${API_BASE}${path}`;
  if (!query) return url;
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== '') params.set(key, String(value));
  }
  const qs = params.toString();
  return qs ? `${url}?${qs}` : url;
}

function messageFromBody(body: unknown, fallback: string): { code: string; message: string } {
  if (body && typeof body === 'object') {
    const b = body as Record<string, unknown>;
    const err = b.error as { code?: string; message?: string; details?: unknown } | undefined;
    if (err?.message) {
      // Validation errors carry field-level detail; surface the first one for a readable message.
      const details = err.details as { loc?: unknown[]; msg?: string }[] | undefined;
      const first = Array.isArray(details) ? details[0] : undefined;
      if (err.code === 'VALIDATION_ERROR' && first?.msg) {
        const field = Array.isArray(first.loc) ? first.loc[first.loc.length - 1] : undefined;
        return { code: err.code, message: field ? `${String(field)}: ${first.msg}` : first.msg };
      }
      return { code: err.code ?? 'ERROR', message: err.message };
    }
    if (typeof b.detail === 'string') return { code: 'ERROR', message: b.detail };
  }
  return { code: 'ERROR', message: fallback };
}

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' };
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;

  let body: BodyInit | undefined;
  if (opts.json !== undefined) {
    headers['Content-Type'] = 'application/json';
    body = JSON.stringify(opts.json);
  } else if (opts.form) {
    body = opts.form; // browser sets the multipart boundary
  }

  let res: Response;
  try {
    res = await fetch(buildUrl(path, opts.query), {
      method: opts.method ?? (body ? 'POST' : 'GET'),
      headers,
      body,
      signal: opts.signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') throw err;
    throw new ApiError(0, 'NETWORK', 'Server se connect nahi ho paaya. Check that the backend is running.');
  }

  const text = await res.text();
  let parsed: unknown = null;
  if (text) {
    try {
      parsed = JSON.parse(text);
    } catch {
      parsed = null;
    }
  }

  if (!res.ok) {
    const { code, message } = messageFromBody(parsed, `Request failed (${res.status}).`);
    // An expired or invalid token on any non-login call ends the session.
    if (res.status === 401 && token && !path.startsWith('/auth/login')) {
      window.dispatchEvent(new Event(UNAUTHORIZED_EVENT));
      throw new ApiError(401, code, 'Session khatam ho gaya. Dobara login karein.');
    }
    throw new ApiError(res.status, code, message);
  }
  return parsed as T;
}

/** Unwrap the standard `{ success, data }` envelope used by most v1 routes. */
async function enveloped<T>(path: string, opts?: RequestOptions): Promise<T> {
  const res = await request<ApiEnvelope<T>>(path, opts);
  return res.data;
}

export const api = {
  health: (signal?: AbortSignal) => enveloped<HealthStatus>('/health', { signal }),

  /* auth — these routes return bare objects, not the envelope */
  register: (username: string, email: string, password: string) =>
    request<User>('/auth/register', { json: { username, email, password } }),
  /** `identifier` may be the username or the account email. */
  login: (identifier: string, password: string) =>
    request<TokenResponse>('/auth/login', { json: { username: identifier, password } }),
  me: (signal?: AbortSignal) => request<User>('/auth/me', { signal }),

  detectDisease: (file: File, opts: { language: Language; includeGradcam: boolean; topK?: number }) => {
    const form = new FormData();
    form.append('file', file);
    return enveloped<DiseaseDetectResult>('/disease/detect', {
      method: 'POST',
      form,
      query: { language: opts.language, include_gradcam: opts.includeGradcam, top_k: opts.topK ?? 3 },
    });
  },

  predictYield: (payload: YieldPredictRequest) =>
    enveloped<YieldPredictResult>('/yield/predict', { json: payload }),
  recommendFertilizer: (payload: FertilizerRequest) =>
    enveloped<FertilizerResult>('/fertilizer/recommend', { json: payload }),
  irrigationStatus: (
    q: { crop_name: string; soil_moisture?: number; temperature_c?: number; rainfall_mm?: number },
    signal?: AbortSignal,
  ) => enveloped<IrrigationResult>('/irrigation/status', { query: q, signal }),

  estimateProfit: (payload: ProfitEstimateRequest) =>
    enveloped<ProfitEstimateResult>('/profit/estimate', { json: payload }),
  compareProfit: (payload: {
    crop_name: string;
    area_acres: number;
    yield_quintals_per_acre: number;
    price_per_quintal_inr: number;
    costs: Record<string, number>;
  }) => enveloped<ProfitCompareResult>('/profit/compare', { json: payload }),

  marketSummary: (q: { crop_name?: string; state?: string; limit?: number } = {}, signal?: AbortSignal) =>
    enveloped<MarketSummary>('/market/summary', { query: q, signal }),
  /* market-intelligence routes return bare objects */
  searchPrices: (payload: { crop: string; state: string; district?: string | null }) =>
    request<MarketSearchResult>('/market/prices/search', { json: payload }),
  analyzePrices: (q: { crop: string; state?: string; district?: string }) =>
    request<MarketAnalysis>('/market/prices/analyze', { query: q }),
};
